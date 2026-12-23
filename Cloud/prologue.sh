#!/usr/bin/env bash
# One command for a prologue session: get the latest scripts, rebuild what changed, and render the stills.
#   bash Cloud/prologue.sh                 # everything
#   FH_CAMS=Cam_A1 bash Cloud/prologue.sh  # one camera
set -uo pipefail
exec < /dev/null                                    # nothing here may wait for the keyboard
cd "$(dirname "${BASH_SOURCE[0]}")/.."
GIT_LFS_SKIP_SMUDGE=1 git pull -q 2>/dev/null
git log --oneline -1
PY="${HOME}/workspace/blender-env/bin/python"
"${PY}" -c 'import cv2' 2>/dev/null || (command -v uv >/dev/null && uv pip install -q --python "${PY}" opencv-python-headless || "${PY}" -m pip install -q opencv-python-headless)
"${PY}" Scripts/unreal/make_dusk_sky.py | tail -1
NOW="$(md5sum < Scripts/unreal/make_textures.py)"
[ "$(cat Renders/textures.md5 2>/dev/null)" = "${NOW}" ] || { "${PY}" Scripts/unreal/make_textures.py | tr '\n' ' '; echo; echo "${NOW}" > Renders/textures.md5; }
for K in mahanagar_old_kit people_kit machine_kit city_kit outer_kit; do
  [ -f "Scripts/blender/kits/${K}.py" ] || continue
  MARK="Renders/blender/${K}.md5"                       # skip a kit whose scripts haven't changed since last time
  DEPS="Scripts/blender/kits/${K}.py Scripts/blender/fh_common.py"
  case "${K}" in machine_kit) DEPS="${DEPS} Scripts/machine_layout.py";; city_kit) DEPS="${DEPS} Scripts/blender/kits/machine_kit.py";;
    people_kit) DEPS="${DEPS} Scripts/blender/kits/people_heads.py";; outer_kit) DEPS="${DEPS} Scripts/outer_city.py Scripts/blender/kits/city_kit.py";; esac
  NOW="$(cat ${DEPS} | md5sum)"
  [ "$(cat "${MARK}" 2>/dev/null)" = "${NOW}" ] && { echo "${K}: same as last time"; continue; }
  "${PY}" "Scripts/blender/kits/${K}.py" --export 2>&1 | grep -E 'exported|rror' | head -3 && echo "${NOW}" > "${MARK}"
done
LINES_MAX=14 bash Cloud/unreal-python.sh Scripts/unreal/build_prologue.py | grep -vE 'unchanged| copies' | cut -c1-170
bash Cloud/unreal-shoot.sh | tail -8
for C in Renders/unreal/Cam_*.png; do ffmpeg -v error -y -i "${C}" -vf scale=900:-1 -q:v 3 "${HOME}/$(basename "${C}" .png).jpg"; done
# contact sheets, four pictures each, for a quick look in Jupyter: sheet-1.jpg, sheet-2.jpg ...
cd "${HOME}" && rm -f sheet-*.jpg && N=1 && set -- Cam_A1 Cam_Crowd Cam_Grains Cam_King Cam_Sky Cam_Rise Cam_Woman Cam_A2 Cam_Strike Cam_City Cam_Street Cam_High
while [ $# -ge 4 ]; do
  ffmpeg -v error -y -i "$1.jpg" -i "$2.jpg" -i "$3.jpg" -i "$4.jpg" -filter_complex "[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack,scale=940:-1" -q:v 2 "sheet-${N}.jpg"
  N=$((N + 1)); shift 4
done
date
