# TRELLIS.2 on the Brev machine

TRELLIS.2 is Microsoft's image-to-3D model. It turns one of Astra's concept images of a hero prop or boat into a textured 3D model (a GLB) in under a minute on the GPUs its authors used. The cleaner (`Scripts/blender/pipeline/clean_generated.py`) then turns that model into an Unreal asset at true size, with its pivot on the ground and LODs. For the game, this means a real model to block scenes with and to judge against the concept before anyone models it by hand. It is a starting point, not final art. `Docs/build/asset-pipeline.md` says which assets should take this route.

> **Untested.** `setup.sh` and `generate.py` were written from the TRELLIS.2 README, `example.py`, `app.py`, `setup.sh` and pipeline source (main branch, read 20 December 2026). They have not been run on a GPU yet. Only `generate.py --dry-run` has been tried. Run them on the test session with two or three images first, and fix whatever fails.

## The GPU it needs

- **What the repo says:** Linux only. An NVIDIA GPU with at least 24 GB of memory. Verified on A100 and H100. CUDA Toolkit 12.4 recommended.
- **Our L4** (see `Cloud/README.md`) has 24 GB: exactly the minimum, and not a card the authors tested. Draft and standard quality should fit. High quality (1536) may run out of memory. If it does, run that batch on an A100 or H100.
- **Speed:** the repo's times on an H100 are about 3 s at 512, 17 s at 1024 and 60 s at 1536 per model, plus the GLB export. An L4 will be slower; we haven't measured it yet.
- **Cost:** `Cloud/README.md` lists the L4 machine at $1.07 an hour plus about $0.06 an hour for disk (checked 18 December 2026). I couldn't confirm prices for bigger GPUs: check the Brev console.
- **Disk:** roughly 30 GB for CUDA 12.4, the conda env and the weights (an estimate). Unreal needs most of the 300 GB disk, so keep an eye on space.

## How to run

1. Start the Brev machine and open a terminal (`Cloud/README.md`). The repo should be in `/home/ubuntu/workspace`.
2. Make a free Hugging Face account. Request access to [facebook/dinov3-vitl16-pretrain-lvd1689m](https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m), the image encoder TRELLIS.2 loads (access is approved by hand, so do this a day ahead). Make a read token, then `export HF_TOKEN=hf_...`.
3. Once per machine: `bash Cloud/trellis/setup.sh`. It installs CUDA 12.4, Miniforge, TRELLIS.2 with its CUDA extensions (the long part), the model weights, and a small `fh-blender` env for the cleaner. Everything goes in `/home/ubuntu/workspace`, so it survives stops.
4. Put the concept images in one folder, each named after its tracker id: `BOAT-03_revati.png`, `PROP-18_half-conch.png`.
5. Try it without the GPU first, then for real:

   ```
   conda activate trellis2
   python Cloud/trellis/generate.py --images ~/concepts --out ~/workspace/generated --dry-run
   python Cloud/trellis/generate.py --images ~/concepts --out ~/workspace/generated
   ```

6. To clean on the same machine, add `--clean --sizes sizes.csv` (below). Cleaning runs on the CPU while the GPU makes the next model. Or download the GLBs and run the cleaner in the workspace or on the PC, where it costs nothing.
7. Download the output folder, then stop the machine in the Brev console.

### sizes.csv

The cleaner needs each asset's real size. One row per image (file name without extension). Give one of length, height or width in metres. `rotate` stands a model upright (three numbers separated by spaces) and `turn` swings it about the vertical (180 puts the bow on +X). The values below are examples, not decided sizes:

```
image,id,part,length,height,width,tris,rotate,turn
BOAT-03_revati,,,7.5,,,,,
PROP-08_bucket,,,,0.35,,,,
PROP-50_crate,PROP-50,crate,,0.5,,4000,,
```

`id` defaults to the start of the file name. `tris` overrides the triangle budget.

## Settings

| Flag | What it does |
| --- | --- |
| `--quality draft` | 512 voxels, 200k-face mesh, 1024 textures. Seconds per model. For trying images. |
| `--quality standard` | 1024 (cascade), 500k, 2048. The repo's demo defaults. The default here. |
| `--quality high` | 1536 (cascade), 1M, 4096. The repo's README example. May not fit on the L4. |
| `--decimate N` | TRELLIS's own reduction before it bakes textures. The textures are baked after this step, so a value nearer the final budget (say twice the LOD0 budget in `asset-pipeline.md`) gives the cleaner less to cut and keeps textures sharper. |
| `--seed N --variants K` | K versions per image, seeds N, N+1, ... Shapes can differ between seeds; make a few and pick one. |
| `--steps N` | Sampling steps for all three stages (the model's default is 12). |
| `--background` | `birefnet` (default) cuts the object out with BiRefNet. `keep` uses the image's own transparency and never runs a remover. `rmbg2` is the repo's default remover, which is non-commercial (see licences). |
| `--preview` | Also renders a turntable `.mp4` and a still `.png` with the repo's renderer. |
| `--attn xformers` | Use xformers if flash-attn wouldn't install. |
| `--skip-existing` | Resume a batch without redoing finished models. |

## What you get

- `<image>_s<seed>.glb`: the model with base colour, metallic, roughness and opacity baked into WebP textures. The cleaner reads them and writes PNG copies named for Unreal.
- `manifest.json`: every setting, the TRELLIS.2 commit, the GPU, each image's checksum, seed, timings, peak GPU memory, any error, and the cleaner's result. Keep it with the asset so a model can be made again.
- `clean/<image>_s<seed>/`: the FBX with LODs, the turnaround sheet and the report (with `--clean`).

## Good input images

- One object, all of it in frame, nothing overlapping it. A three-quarter view from slightly above shows the most.
- Plain, even light and no strong shadows: TRELLIS.2 bakes what it sees into the colour texture, and Unreal adds its own light.
- A transparent background is best (ask Astra to export PNGs with alpha). Then use `--background keep`.
- The model can't tell bow from stern. If the turnaround shows it facing the wrong way, rerun the cleaner with `--turn 180`.

## Licences

- **TRELLIS.2 code and the TRELLIS.2-4B weights:** MIT (stated in the repo README, its LICENSE file and the model card). Commercial use is allowed; keep the copyright notice.
- **nvdiffrast** (NVIDIA, v0.4.0, used by the repo's GLB export to bake textures) and **nvdiffrec** (NVIDIA, used for the preview renders): the NVIDIA Source Code License, which allows use "non-commercially", meaning "for research or evaluation purposes only". Every GLB export runs nvdiffrast. **This is the open question for a game that will be sold.** Get advice, or a licence from NVIDIA, before shipping assets made this way, or replace the texture-baking step.
  - **Cleared for Five Hearts:** The owner contacted NVIDIA through NVIDIA Inception (December 2026); NVIDIA said using it for the game is fine and they only need the game's name at launch. Keep NVIDIA's written reply with the project's records.
- **CuMesh and FlexGEMM** (the repo author's mesh and sparse-convolution libraries): MIT.
- **DINOv3** (Meta's image encoder that TRELLIS.2 loads): the DINOv3 License, gated on Hugging Face. It allows use and derivative works; anyone who redistributes DINOv3 itself must include the licence and show "Built with DINOv3". We don't ship DINOv3, only models made with it.
- **Background removal:** the repo's default, briaai/RMBG-2.0, is CC BY-NC 4.0 (non-commercial). `generate.py` uses ZhengPeng7/BiRefNet (MIT) instead, or no remover at all with `--background keep`.
- flash-attn and the other pip packages weren't checked one by one.
