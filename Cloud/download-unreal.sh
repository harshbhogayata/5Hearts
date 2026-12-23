#!/usr/bin/env bash
# Downloads the Linux build of Unreal Engine straight onto this machine, then unpacks it.
#
# Epic's download links only work for the person who is signed in, and they expire. So:
#   1. In your browser, open https://www.unrealengine.com/linux and sign in.
#   2. Right-click "Download" next to Linux_Unreal_Engine_5.9.0.zip and choose "Copy link address".
#   3. Run: bash Cloud/download-unreal.sh
#   4. Paste the link once when asked. It starts by itself. The link isn't shown or saved anywhere.
#
# If the download stops half way, run it again with a fresh link: it carries on from where it stopped.
set -euo pipefail

WORKSPACE="${WORKSPACE:-$HOME/workspace}"
ZIP="${WORKSPACE}/downloads/Linux_Unreal_Engine_5.9.0.zip"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$(dirname "${ZIP}")"

command -v aria2c >/dev/null || { sudo apt-get update -qq; sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq aria2 unzip; }

# Reads the paste as soon as it lands, so there's no need to press Enter. The link itself stays hidden.
echo
echo "  Click here and paste the Unreal 5.9.0 link ONCE (Ctrl+V). It starts by itself."
echo
RAW=""
IFS= read -rs -n1 RAW || true
while IFS= read -rs -t 1.5 -n 100000 CHUNK || [ -n "${CHUNK:-}" ]; do
  RAW+="${CHUNK}"
  CHUNK=""
done
# Pasted more than once? Keep only the first copy.
LINK="$(printf '%s' "${RAW}" | grep -o 'https://.*' | head -n1 | sed 's#\(.\)https://.*#\1#; s#[[:space:]].*##' || true)"
unset RAW CHUNK
case "${LINK}" in
  https://*) echo "  Got it (${#LINK} characters). Starting the download." ;;
  *) echo "  That wasn't a link. Copy it again from the Unreal page and run this again."; exit 1 ;;
esac

# The link goes in through standard input, so it doesn't show up in the process list or shell history.
printf '%s\n' "${LINK}" | aria2c --input-file=- --continue=true --max-connection-per-server=16 --split=16 \
  --min-split-size=20M --file-allocation=none --auto-file-renaming=false --allow-overwrite=true \
  --summary-interval=20 --console-log-level=error \
  --dir="$(dirname "${ZIP}")" --out="$(basename "${ZIP}")"
unset LINK

SIZE_GB=$(( $(stat -c %s "${ZIP}") / 1000000000 ))
echo "Downloaded ${SIZE_GB} GB"
if [ "${SIZE_GB}" -lt 35 ]; then
  echo "That's too small: Unreal 5.9.0 is about 41 GB. The link probably expired. Copy a fresh one and run this again."
  exit 1
fi

bash "${HERE}/install-unreal.sh" "${ZIP}"
