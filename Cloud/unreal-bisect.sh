#!/usr/bin/env bash
# Finds which part of the prologue level crashes the graphics card: renders it several times, leaving a
# different part out each time, and prints one line per try. Nothing is saved to the level.
#   bash Cloud/unreal-bisect.sh                    # the standard set
#   bash Cloud/unreal-bisect.sh "Clouds" "City_"   # your own: each argument is a list of label starts to leave out
#   bash Cloud/unreal-bisect.sh "r.Nanite=0" plain # or a render setting to change, or "plain" for a plain material
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
[ "$#" -gt 0 ] || set -- "SM_MO,City_" "Clouds,SkyLight,Haze,Sky,Grade" "City_" "SM_MO" "Clouds" "SkyLight" "Haze"
BASE="r.RDG.AsyncCompute=0,r.Lumen.HardwareRayTracing=0,r.LumenScene.Lighting.AsyncCompute=0,r.Nanite=0"
for DROP in "$@"; do
  unset FH_DROP FH_PLAIN FH_CVARS
  case "${DROP}" in
    plain) export FH_PLAIN=1 ;;
    r.*) export FH_CVARS="${BASE},${DROP}" ;;
    *) export FH_DROP="${DROP}" ;;
  esac
  OUT="$(FH_CAMS="${FH_CAMS:-Cam_A1}" FH_WARM="${FH_WARM:-120}" bash "${HERE}/Cloud/unreal-shoot.sh" 2>&1)"
  if grep -q '^OK' <<< "${OUT}"; then R="ok     "; else R="CRASHED"; fi
  cp "${HERE}/Renders/unreal/Cam_A1.png" "/tmp/bisect_$(tr -c 'A-Za-z0-9\n' '_' <<< "${DROP}").png" 2>/dev/null
  echo "${R}  ${DROP}   $(grep -oE '[0-9]+ graphics faults' <<< "${OUT}")   $(grep -oE 'left out [0-9]+' <<< "${OUT}")   $(grep -A1 'busy with' <<< "${OUT}" | tail -1 | grep -oE '[^>]+>[^>]+>?$' | tr -s ' ' | cut -c1-90)"
done
