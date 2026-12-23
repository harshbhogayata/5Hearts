#!/usr/bin/env bash
# Downloads the Linux build of Unreal Engine straight onto this machine, then unpacks it.
#
# Epic's download links only work for the person who is signed in, and they expire. So:
#   1. In your browser, open https://www.unrealengine.com/linux and sign in.
#   2. Right-click "Download" next to Linux_Unreal_Engine_5.9.0.zip and choose "Copy link address".
#   3. Run: bash Cloud/download-unreal.sh
#   4. Paste the link when asked and press Enter. It isn't shown or saved anywhere.
#
# If the download stops half way, run it again with a fresh link: it carries on from where it stopped.
set -euo pipefail

WORKSPACE="${WORKSPACE:-$HOME/workspace}"
ZIP="${WORKSPACE}/downloads/Linux_Unreal_Engine_5.9.0.zip"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$(dirname "${ZIP}")"

command -v aria2c >/dev/null || { sudo apt-get update -qq; sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq aria2 unzip; }

read -rsp "Paste the Unreal 5.9.0 download link and press Enter: " LINK
echo
case "${LINK}" in
  https://*) ;;
  *) echo "That doesn't look like a link. It should start with https://"; exit 1 ;;
esac

# The link goes in through standard input, so it doesn't show up in the process list or shell history.
printf '%s\n' "${LINK}" | aria2c --input-file=- --continue=true --max-connection-per-server=16 --split=16 \
  --min-split-size=20M --file-allocation=none --auto-file-renaming=false --allow-overwrite=true \
  --summary-interval=30 --console-log-level=warn \
  --dir="$(dirname "${ZIP}")" --out="$(basename "${ZIP}")"
unset LINK

SIZE_GB=$(( $(stat -c %s "${ZIP}") / 1000000000 ))
echo "Downloaded ${SIZE_GB} GB"
if [ "${SIZE_GB}" -lt 35 ]; then
  echo "That's too small: Unreal 5.9.0 is about 41 GB. The link probably expired. Copy a fresh one and run this again."
  exit 1
fi

bash "${HERE}/install-unreal.sh" "${ZIP}"
