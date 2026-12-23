#!/usr/bin/env bash
# Puts Blender's Python module on the Brev machine, so the scripts in Scripts/blender can make the
# 3D pieces right where Unreal imports them. Run once: bash Cloud/setup-blender.sh
# Then: ~/workspace/blender-env/bin/python Scripts/blender/kits/mahanagar_old_kit.py --export
set -euo pipefail
ENV="${HOME}/workspace/blender-env"
PYV="${BLENDER_PYTHON:-3.13}"
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libxi6 libxkbcommon0 libxxf86vm1 libxfixes3 libgl1 libegl1 libsm6 >/dev/null
UV="$(command -v uv || true)"
if [ -z "${UV}" ]; then  # Brev's own Python environment has no pip, so use the system's
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-pip >/dev/null
  /usr/bin/python3 -m pip install --user -q uv
  UV="$(/usr/bin/python3 -m site --user-base)/bin/uv"
fi
"${UV}" venv -q --clear --python "${PYV}" "${ENV}"
"${UV}" pip install -q --python "${ENV}/bin/python" bpy==5.3.1 numpy pillow
"${ENV}/bin/python" -c "import bpy; print('Blender', bpy.app.version_string, 'is ready')"
