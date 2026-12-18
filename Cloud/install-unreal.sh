#!/usr/bin/env bash
# Unpacks the Linux build of Unreal Engine downloaded from https://www.unrealengine.com/linux
# Usage: bash Cloud/install-unreal.sh /path/to/Linux_Unreal_Engine_5.9.x.zip
set -euo pipefail

ZIP="${1:?Usage: bash Cloud/install-unreal.sh /path/to/Linux_Unreal_Engine_5.9.x.zip}"
DEST="${UE_INSTALL_DIR:-/home/ubuntu/workspace/UnrealEngine}"

FREE_GB="$(df -BG --output=avail "$(dirname "${DEST}")" | tail -n1 | tr -dc '0-9')"
echo "Free disk space: ${FREE_GB} GB"
if [ "${FREE_GB}" -lt 150 ]; then
  echo "Unpacking Unreal can need 150 to 200 GB free. Make room or grow the disk first."
  exit 1
fi

mkdir -p "${DEST}"
echo "Unpacking into ${DEST} (this takes a while)"
unzip -q "${ZIP}" -d "${DEST}"

EDITOR_BIN="$(find "${DEST}" -path '*/Engine/Binaries/Linux/UnrealEditor' -type f | head -n1)"
if [ -z "${EDITOR_BIN}" ]; then
  echo "Couldn't find UnrealEditor inside ${DEST}. Check the zip."
  exit 1
fi
UE_ROOT="${EDITOR_BIN%/Engine/Binaries/Linux/UnrealEditor}"

if ! grep -q 'export UE_ROOT=' ~/.bashrc; then
  echo "export UE_ROOT=\"${UE_ROOT}\"" >> ~/.bashrc
fi

echo
echo "Unreal is in ${UE_ROOT}"
echo "Open a new terminal (or run: source ~/.bashrc) so UE_ROOT is set."
echo "Once it works, delete the zip to free about 40 GB: rm \"${ZIP}\""
