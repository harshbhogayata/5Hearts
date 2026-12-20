#!/usr/bin/env python3
"""Batch image-to-3D with TRELLIS.2: one textured GLB per concept image, plus a manifest.

UNTESTED on a GPU: written from the TRELLIS.2 README, example.py, app.py and the pipeline source
(github.com/microsoft/TRELLIS.2, main branch, read 20 December 2026). Only --dry-run has been run.
Try two or three images on the test session first. See Cloud/trellis/README.md.

    conda activate trellis2
    python Cloud/trellis/generate.py --images concepts/ --out generated/ --dry-run
    python Cloud/trellis/generate.py --images concepts/ --out generated/
    python Cloud/trellis/generate.py --images concepts/ --out generated/ --quality high --variants 3
    python Cloud/trellis/generate.py --images concepts/ --out generated/ --clean --sizes sizes.csv

Name each image after its tracker id, e.g. BOAT-03_revati.png. Output per image and seed:
    <out>/<image name>_s<seed>.glb          the model, PBR textures as WebP, Y-up (glTF)
    <out>/<image name>_s<seed>.mp4 / .png   a turntable and one still (with --preview)
    <out>/clean/<image name>_s<seed>/       the cleaner's FBX, LODs, turnaround and report (with --clean)
    <out>/manifest.json                     every setting, seed, timing and file, rewritten as it goes
"""
import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CLEANER = os.path.join(REPO, "Scripts", "blender", "pipeline", "clean_generated.py")
WORKSPACE = os.environ.get("WORKSPACE", "/home/ubuntu/workspace")
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")
ID_RE = re.compile(r"^([A-Z]+-\d+)")

# Quality presets. "standard" matches the repo's web demo defaults (1024, 500k, 2048);
# "high" matches its README example (1536 via the cascade, 1M, 4096).
QUALITY = {
    "draft": {"resolution": "512", "decimate": 200_000, "texture": 1024},
    "standard": {"resolution": "1024", "decimate": 500_000, "texture": 2048},
    "high": {"resolution": "1536", "decimate": 1_000_000, "texture": 4096},
}
PIPELINE_TYPE = {"512": "512", "1024": "1024_cascade", "1536": "1536_cascade"}  # as in the repo's app.py

# The repo's pipeline.json removes backgrounds with briaai/RMBG-2.0, which is licensed for
# non-commercial use only. BiRefNet (MIT) is the model the repo's BiRefNet class defaults to.
BACKGROUND_MODELS = {"birefnet": "ZhengPeng7/BiRefNet", "keep": "ZhengPeng7/BiRefNet", "rmbg2": None}


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Batch image-to-3D with TRELLIS.2.")
    p.add_argument("--images", required=True, help="folder of concept images (.png .jpg .webp)")
    p.add_argument("--out", required=True, help="output folder")
    p.add_argument("--quality", choices=QUALITY, default="standard")
    p.add_argument("--resolution", choices=PIPELINE_TYPE, help="override the preset's voxel resolution")
    p.add_argument("--decimate", type=int, help="TRELLIS's own mesh decimation target before texture baking")
    p.add_argument("--texture", type=int, choices=(1024, 2048, 4096), help="texture size")
    p.add_argument("--steps", type=int, help="sampling steps for all three stages (model default: 12)")
    p.add_argument("--seed", type=int, default=0, help="first seed (default 0)")
    p.add_argument("--variants", type=int, default=1, help="seeds per image: seed, seed+1, ... (default 1)")
    p.add_argument("--background", choices=BACKGROUND_MODELS, default="birefnet",
                   help="birefnet: cut out with BiRefNet (MIT, default); keep: images must already have a "
                        "transparent background; rmbg2: the repo's default remover (non-commercial licence)")
    p.add_argument("--attn", choices=("flash-attn", "xformers"), default="flash-attn",
                   help="attention backend (xformers if flash-attn wouldn't install)")
    p.add_argument("--preview", action="store_true", help="also render a turntable .mp4 and a still .png")
    p.add_argument("--skip-existing", action="store_true", help="skip outputs that already exist (resume a batch)")
    p.add_argument("--trellis-dir", default=os.environ.get("TRELLIS_DIR", os.path.join(WORKSPACE, "TRELLIS.2")))
    p.add_argument("--model", default=os.environ.get("TRELLIS_WEIGHTS", os.path.join(WORKSPACE, "weights", "TRELLIS.2-4B")),
                   help="local weights folder (made by setup.sh) or a Hugging Face id")
    p.add_argument("--clean", action="store_true", help="run clean_generated.py on each GLB (needs --sizes)")
    p.add_argument("--sizes", help="CSV with columns image,id,part,length,height,width,tris,rotate,turn")
    p.add_argument("--clean-python", default=default_clean_python(), help="a Python with Blender's bpy module")
    p.add_argument("--dry-run", action="store_true", help="list the jobs and settings without loading the model")
    a = p.parse_args(argv)
    preset = QUALITY[a.quality]
    a.resolution = a.resolution or preset["resolution"]
    a.decimate = a.decimate or preset["decimate"]
    a.texture = a.texture or preset["texture"]
    if a.clean and not a.sizes:
        p.error("--clean needs --sizes, so the cleaner knows each asset's real size")
    return a


def default_clean_python():
    if os.environ.get("FH_BLENDER_PYTHON"):
        return os.environ["FH_BLENDER_PYTHON"]
    conda = os.environ.get("CONDA_EXE")
    if conda:
        p = os.path.join(os.path.dirname(os.path.dirname(conda)), "envs", "fh-blender", "bin", "python")
        if os.path.exists(p):
            return p
    return "python3"


def read_sizes(path):
    """Rows keyed by image name (without extension)."""
    if not path:
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {row["image"].strip(): row for row in csv.DictReader(f) if row.get("image")}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_head(path):
    try:
        return subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def jobs(a, sizes):
    out = []
    for name in sorted(os.listdir(a.images)):
        stem, ext = os.path.splitext(name)
        if ext.lower() not in IMAGE_EXTS:
            continue
        row = sizes.get(stem, {})
        m = ID_RE.match(stem)
        asset_id = (row.get("id") or "").strip() or (m.group(1) if m else None)
        for seed in range(a.seed, a.seed + a.variants):
            out.append({"image": os.path.join(a.images, name), "stem": stem, "id": asset_id,
                        "seed": seed, "sizes": row, "glb": os.path.join(a.out, f"{stem}_s{seed}.glb")})
    return out


def clean_command(a, job):
    """The clean_generated.py command for one GLB, or None (with the reason) if sizes are missing."""
    row = job["sizes"]
    if not job["id"]:
        return None, "no tracker id in the file name or sizes.csv"
    size = next(((k, row[k].strip()) for k in ("length", "height", "width") if (row.get(k) or "").strip()), None)
    if not size:
        return None, "no length, height or width in sizes.csv"
    cmd = [a.clean_python, CLEANER, job["glb"], "--id", job["id"], f"--{size[0]}", size[1],
           "--out", os.path.join(a.out, "clean", f"{job['stem']}_s{job['seed']}")]
    for key in ("part", "tris", "rotate", "turn"):
        value = (row.get(key) or "").strip()
        if value:
            if key == "rotate":  # written "90 0 0" in the CSV, since commas would split the column
                value = ",".join(re.split(r"[\s,;]+", value))
            cmd += [f"--{key}", value]
    return cmd, None


def run_cleaner(cmd):
    t = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    report = next((ln.split("-> ", 1)[1].strip() for ln in p.stdout.splitlines() if ln.startswith("cleaned ")), None)
    return {"command": cmd, "ok": p.returncode == 0, "seconds": round(time.time() - t, 1), "out": report,
            "log_tail": (p.stdout + p.stderr)[-1500:] if p.returncode else None}


def write_manifest(a, manifest):
    os.makedirs(a.out, exist_ok=True)
    tmp = os.path.join(a.out, "manifest.json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    os.replace(tmp, os.path.join(a.out, "manifest.json"))


def has_alpha(image):
    import numpy as np
    return image.mode == "RGBA" and not np.all(np.array(image)[:, :, 3] == 255)


def load_pipeline(a):
    """Load TRELLIS.2 the way the repo's example.py does, optionally with a different background
    remover: from_pretrained reads the model's pipeline.json, so we write a copy that names
    another remover next to it and load that (needs a local copy of the weights)."""
    os.environ["ATTN_BACKEND"] = a.attn
    os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR", "1")
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")  # the repo sets this to save memory
    sys.path.insert(0, a.trellis_dir)
    from trellis2.pipelines import Trellis2ImageTo3DPipeline

    model, config = a.model, "pipeline.json"
    remover = BACKGROUND_MODELS[a.background]
    if remover:
        if not os.path.exists(os.path.join(model, "pipeline.json")):
            from huggingface_hub import snapshot_download
            repo = "microsoft/TRELLIS.2-4B" if os.path.isabs(a.model) else a.model
            local = a.model if os.path.isabs(a.model) else os.path.join(WORKSPACE, "weights", repo.split("/")[-1])
            model = snapshot_download(repo, local_dir=local)
        with open(os.path.join(model, "pipeline.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        cfg["args"]["rembg_model"] = {"name": "BiRefNet", "args": {"model_name": remover}}
        config = "pipeline_fivehearts.json"
        with open(os.path.join(model, config), "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=4)
    pipeline = Trellis2ImageTo3DPipeline.from_pretrained(model, config_file=config)
    pipeline.cuda()
    return pipeline


def main(argv=None):
    a = parse_args(argv)
    sizes = read_sizes(a.sizes)
    todo = jobs(a, sizes)
    settings = {"quality": a.quality, "resolution": a.resolution, "pipeline_type": PIPELINE_TYPE[a.resolution],
                "decimation_target": a.decimate, "texture_size": a.texture, "steps": a.steps or "model default",
                "background": a.background, "attention": a.attn, "glb_export": "o_voxel.postprocess.to_glb, "
                "remesh=True, remesh_band=1, remesh_project=0, WebP textures (as in the repo's example.py)"}
    manifest = {"tool": "TRELLIS.2", "trellis_dir": a.trellis_dir, "trellis_commit": git_head(a.trellis_dir),
                "model": a.model, "settings": settings,
                "started": datetime.datetime.now().isoformat(timespec="seconds"), "items": []}
    print(f"{len(todo)} job(s) from {a.images}: {json.dumps(settings)}")
    if a.dry_run:
        for j in todo:
            cmd, why = clean_command(a, j) if a.clean else (None, None)
            print(f"  {os.path.basename(j['image'])} seed {j['seed']} -> {os.path.relpath(j['glb'], a.out)}"
                  + (f"\n    clean: {' '.join(cmd[1:])}" if cmd else (f"\n    clean skipped: {why}" if why else "")))
        return manifest

    os.makedirs(a.out, exist_ok=True)
    import imageio
    import o_voxel
    import torch
    from PIL import Image

    pipeline = load_pipeline(a)
    manifest["gpu"] = torch.cuda.get_device_name(0)
    manifest["gpu_memory_gb"] = round(torch.cuda.get_device_properties(0).total_memory / 2**30, 1)
    envmap = None
    if a.preview:
        import cv2
        from trellis2.renderers import EnvMap
        from trellis2.utils import render_utils
        hdri = os.path.join(a.trellis_dir, "assets", "hdri", "forest.exr")
        envmap = EnvMap(torch.tensor(cv2.cvtColor(cv2.imread(hdri, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGR2RGB),
                                     dtype=torch.float32, device="cuda"))
    stage = {"steps": a.steps} if a.steps else {}
    cleaners = ThreadPoolExecutor(max_workers=1)  # cleaning runs on the CPU while the GPU makes the next model
    pending = []

    for j in todo:
        item = {"image": j["image"], "image_sha256": sha256(j["image"]), "id": j["id"], "seed": j["seed"],
                "glb": os.path.relpath(j["glb"], a.out)}
        manifest["items"].append(item)
        try:
            if a.skip_existing and os.path.exists(j["glb"]):
                item["status"] = "skipped (exists)"
            else:
                image = Image.open(j["image"])
                if image.mode in ("P", "LA") or "transparency" in image.info:
                    image = image.convert("RGBA")  # the pipeline only reads transparency from RGBA images
                if a.background == "keep" and not has_alpha(image):
                    raise ValueError("--background keep needs a transparent background in the image")
                torch.cuda.reset_peak_memory_stats()
                t = time.time()
                mesh = pipeline.run(image, seed=j["seed"], pipeline_type=PIPELINE_TYPE[a.resolution],
                                    sparse_structure_sampler_params=stage, shape_slat_sampler_params=stage,
                                    tex_slat_sampler_params=stage)[0]
                mesh.simplify(16777216)  # nvdiffrast limit, as in the repo's example
                item["generate_seconds"] = round(time.time() - t, 1)
                if envmap is not None:
                    frames = render_utils.make_pbr_vis_frames(render_utils.render_video(mesh, envmap=envmap))
                    base = os.path.splitext(j["glb"])[0]
                    imageio.mimsave(base + ".mp4", frames, fps=15)
                    Image.fromarray(frames[0]).save(base + ".png")
                    item["preview"] = os.path.relpath(base + ".mp4", a.out)
                t = time.time()
                glb = o_voxel.postprocess.to_glb(
                    vertices=mesh.vertices, faces=mesh.faces, attr_volume=mesh.attrs, coords=mesh.coords,
                    attr_layout=mesh.layout, voxel_size=mesh.voxel_size, aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
                    decimation_target=a.decimate, texture_size=a.texture, remesh=True, remesh_band=1,
                    remesh_project=0, verbose=False)
                glb.export(j["glb"], extension_webp=True)
                item["export_seconds"] = round(time.time() - t, 1)
                item["peak_gpu_memory_gb"] = round(torch.cuda.max_memory_allocated() / 2**30, 1)
                item["status"] = "ok"
                del mesh, glb
                torch.cuda.empty_cache()
            if a.clean and item["status"] != "failed":
                cmd, why = clean_command(a, j)
                if cmd:
                    pending.append((item, cleaners.submit(run_cleaner, cmd)))
                else:
                    item["clean"] = {"ok": False, "skipped": why}
        except Exception as e:  # noqa: BLE001  keep the batch going; the manifest records the failure
            item["status"] = "failed"
            item["error"] = f"{type(e).__name__}: {e}"
            torch.cuda.empty_cache()
        print(f"{os.path.basename(j['image'])} seed {j['seed']}: {item['status']}"
              + (f" ({item.get('generate_seconds')} s + {item.get('export_seconds')} s export)" if item["status"] == "ok" else "")
              + (f" - {item['error']}" if "error" in item else ""))
        write_manifest(a, manifest)

    for item, future in pending:
        item["clean"] = future.result()
        print(f"cleaned {item['glb']}: {'ok' if item['clean']['ok'] else 'FAILED'}")
    cleaners.shutdown()
    manifest["finished"] = datetime.datetime.now().isoformat(timespec="seconds")
    write_manifest(a, manifest)
    failed = [i for i in manifest["items"] if i["status"] == "failed" or not i.get("clean", {"ok": True}).get("ok", True)]
    print(f"done: {len(manifest['items'])} item(s), {len(failed)} with problems. Manifest: {os.path.join(a.out, 'manifest.json')}")
    return manifest


if __name__ == "__main__":
    main()
