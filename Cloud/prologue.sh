#!/usr/bin/env bash
# One command for a prologue session: get the latest scripts, rebuild what changed, and render the stills.
#   bash Cloud/prologue.sh                 # everything
#   FH_CAMS=Cam_A1 bash Cloud/prologue.sh  # one camera
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
GIT_LFS_SKIP_SMUDGE=1 git pull -q 2>/dev/null
git log --oneline -1
PY="${HOME}/workspace/blender-env/bin/python"
"${PY}" -c 'import cv2' 2>/dev/null || (command -v uv >/dev/null && uv pip install -q --python "${PY}" opencv-python-headless || "${PY}" -m pip install -q opencv-python-headless)
"${PY}" Scripts/unreal/make_dusk_sky.py | tail -1
for K in mahanagar_old_kit people_kit machine_kit; do
  [ -f "Scripts/blender/kits/${K}.py" ] && "${PY}" "Scripts/blender/kits/${K}.py" --export 2>&1 | grep -E 'exported|rror' | head -3
done
LINES_MAX=14 bash Cloud/unreal-python.sh Scripts/unreal/build_prologue.py | grep -vE 'unchanged| copies' | cut -c1-170
bash Cloud/unreal-shoot.sh | tail -8
for C in Renders/unreal/Cam_*.png; do ffmpeg -v error -y -i "${C}" -vf scale=900:-1 -q:v 3 "${HOME}/$(basename "${C}" .png).jpg"; done
date
