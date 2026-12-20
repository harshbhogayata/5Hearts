#!/usr/bin/env bash
# One-time setup for TRELLIS.2, Microsoft's image-to-3D model, on a Brev GPU machine (Ubuntu).
# Follows the TRELLIS.2 README: clone the repo with its submodules, then source the repo's own
# setup.sh with all its flags. That makes a conda env called trellis2 (Python 3.10, PyTorch 2.6,
# CUDA 12.4) and compiles the CUDA extensions. This script also makes a small fh-blender env so
# Scripts/blender/pipeline/clean_generated.py can run on the same machine.
#
# UNTESTED: written from the TRELLIS.2 README and setup.sh (main branch, read 20 December 2026).
# It has not been run on a GPU machine yet. Run it on the test session first and fix what fails.
#
# Settings (environment variables):
#   WORKSPACE      where everything goes (default /home/ubuntu/workspace, which survives stops)
#   TRELLIS_REF    TRELLIS.2 branch or commit to use (default main; pin one once it works)
#   HF_TOKEN       a Hugging Face read token; the DINOv3 image encoder TRELLIS.2 loads is gated
#   MAX_JOBS       parallel compile jobs for the CUDA extensions (default 4, to fit in 32 GB RAM)
#   SKIP_CLEANER=1 don't make the fh-blender env
set -euo pipefail

WORKSPACE="${WORKSPACE:-/home/ubuntu/workspace}"
TRELLIS_DIR="${WORKSPACE}/TRELLIS.2"
WEIGHTS_DIR="${WORKSPACE}/weights/TRELLIS.2-4B"
CONDA_DIR="${WORKSPACE}/miniforge3"
TRELLIS_REF="${TRELLIS_REF:-main}"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
FLAGS="--basic --flash-attn --nvdiffrast --nvdiffrec --cumesh --o-voxel --flexgemm"

echo "== 1/7 GPU"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
VRAM_MB="$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -n1 | tr -d ' ')"
# A 24 GB card reports about 23,000 MiB.
if [ "${VRAM_MB}" -lt 22500 ]; then
  echo "TRELLIS.2 needs an NVIDIA GPU with at least 24 GB of memory; this one has ${VRAM_MB} MiB."
  exit 1
fi

echo "== 2/7 Build tools"
sudo apt-get update
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y \
  git build-essential ninja-build curl libjpeg-dev zlib1g-dev

echo "== 3/7 CUDA Toolkit 12.4 (the README's recommended version for compiling the extensions)"
if [ ! -x /usr/local/cuda-12.4/bin/nvcc ]; then
  . /etc/os-release
  DISTRO="ubuntu${VERSION_ID//./}"
  curl -fsSL "https://developer.download.nvidia.com/compute/cuda/repos/${DISTRO}/x86_64/cuda-keyring_1.1-1_all.deb" \
    -o /tmp/cuda-keyring.deb
  sudo dpkg -i /tmp/cuda-keyring.deb
  sudo apt-get update
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y cuda-toolkit-12-4 || {
    echo "No cuda-toolkit-12-4 package for Ubuntu ${VERSION_ID}. Install CUDA 12.4 from"
    echo "https://developer.nvidia.com/cuda-12-4-0-download-archive (runfile, toolkit only), then rerun."
    exit 1
  }
fi
export CUDA_HOME=/usr/local/cuda-12.4
export PATH="${CUDA_HOME}/bin:${PATH}"
nvcc --version | tail -n1

echo "== 4/7 Conda (Miniforge, which uses the free conda-forge channel)"
if ! command -v conda >/dev/null 2>&1; then
  if [ ! -x "${CONDA_DIR}/bin/conda" ]; then
    curl -fsSL https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh \
      -o /tmp/miniforge.sh
    bash /tmp/miniforge.sh -b -p "${CONDA_DIR}"
  fi
  export PATH="${CONDA_DIR}/bin:${PATH}"
fi
eval "$(conda shell.bash hook)"
export CONDA_ALWAYS_YES=true  # the repo's setup.sh runs 'conda create' without -y

echo "== 5/7 TRELLIS.2 and its CUDA extensions (this is the long step)"
if [ ! -d "${TRELLIS_DIR}/.git" ]; then
  git clone -b main https://github.com/microsoft/TRELLIS.2.git --recursive "${TRELLIS_DIR}"
fi
cd "${TRELLIS_DIR}"
git fetch --quiet origin || true
git checkout "${TRELLIS_REF}"
git submodule update --init --recursive
echo "TRELLIS.2 at $(git rev-parse --short HEAD)"
export MAX_JOBS="${MAX_JOBS:-4}"
# The repo's setup.sh is written to be sourced (it calls 'conda activate' and 'return'),
# and it doesn't stop on errors, so the check below says what actually got installed.
set +eu
if conda env list | grep -qE '^trellis2[[:space:]]'; then
  conda activate trellis2
  # shellcheck disable=SC1091,SC2086
  . ./setup.sh ${FLAGS}
else
  # shellcheck disable=SC1091,SC2086
  . ./setup.sh --new-env ${FLAGS}
fi
set -eu
cd "${TRELLIS_DIR}"
conda activate trellis2
python - <<'EOF'
import importlib
import torch
print("torch", torch.__version__, "CUDA", torch.version.cuda, "GPU available:", torch.cuda.is_available())
missing = []
for m in ("flash_attn", "nvdiffrast.torch", "nvdiffrec_render", "cumesh", "flex_gemm", "o_voxel"):
    try:
        importlib.import_module(m)
        print("  ok     ", m)
    except Exception as e:  # noqa: BLE001
        print("  MISSING", m, "-", e)
        missing.append(m)
if "flash_attn" in missing:
    print("flash-attn didn't build. Try: pip install flash-attn==2.7.3 --no-build-isolation")
    print("or install an xformers build that matches torch 2.6.0 and run generate.py with --attn xformers.")
EOF

echo "== 6/7 TRELLIS.2-4B weights (MIT licence)"
python - <<EOF
from huggingface_hub import snapshot_download
print("weights in", snapshot_download("microsoft/TRELLIS.2-4B", local_dir="${WEIGHTS_DIR}"))
EOF
if [ -z "${HF_TOKEN:-}" ]; then
  echo "HF_TOKEN isn't set. generate.py also loads the gated DINOv3 image encoder: request access at"
  echo "https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m, make a read token, and export HF_TOKEN."
fi

echo "== 7/7 Cleaner env (Blender's Python module, for clean_generated.py)"
if [ "${SKIP_CLEANER:-0}" != "1" ]; then
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y \
    libxrender1 libxxf86vm1 libxfixes3 libxi6 libxkbcommon0 libsm6 libgl1 libegl1
  conda env list | grep -qE '^fh-blender[[:space:]]' || conda create -n fh-blender python=3.13
  conda run -n fh-blender pip install bpy==5.3.1 pillow numpy
  conda run -n fh-blender python -c "import bpy; print('bpy', bpy.app.version_string)"
fi

echo
echo "Done. Next, in a new terminal:"
echo "  export HF_TOKEN=...            # if not already set"
echo "  conda activate trellis2"
echo "  python ${REPO_DIR}/Cloud/trellis/generate.py --images /path/to/concepts --out ${WORKSPACE}/generated"
echo "When you finish: download the output folder, then stop the machine in the Brev console."
