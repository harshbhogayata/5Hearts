#!/usr/bin/env bash
# Renders the prologue's opening cut and turns it into a small video in the home folder (opening.mp4).
#   bash Cloud/render-opening.sh
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UE_ROOT="${UE_ROOT:-$HOME/workspace/UnrealEngine}"
OUT="${HERE}/Renders/opening"
rm -rf "${OUT}"; mkdir -p "${OUT}"
timeout "${FH_TIMEOUT:-2400}" "${UE_ROOT}/Engine/Binaries/Linux/UnrealEditor" "${HERE}/FiveHearts.uproject" /Game/Maps/Prologue_Plaza -game \
  -LevelSequence="/Game/Prologue/Seq_Opening.Seq_Opening" -MoviePipelineConfig="/Game/Prologue/Cfg_Draft.Cfg_Draft" \
  -RenderOffscreen -unattended -nosplash -nosound -notexturestreaming -windowed -resx=1280 -resy=720 \
  -dpcvars="r.RDG.AsyncCompute=0,r.Lumen.HardwareRayTracing=0,r.LumenScene.Lighting.AsyncCompute=0,r.Nanite=0" \
  -stdout -FullStdOutLogOutput > "${HOME}/render-opening.log" 2>&1
echo "ended with code $?, $(ls "${OUT}" | wc -l) frames"
grep -E 'LogMovieRenderPipeline: (Error|Warning)|Fatal|DEVICE_LOST' "${HOME}/render-opening.log" | cut -c1-200 | tail -5
PY="${HOME}/workspace/blender-env/bin/python"
"${PY}" "${HERE}/Scripts/opening_sound.py" "${HOME}/opening.wav"
[ -n "$(ls -A "${OUT}")" ] && ffmpeg -v error -y -framerate 24 -pattern_type glob -i "${OUT}/*.jpeg" -i "${HOME}/opening.wav" -c:v libx264 -crf 21 -pix_fmt yuv420p \
  -c:a aac -b:a 160k -shortest -movflags +faststart "${HOME}/opening.mp4" && ls -la "${HOME}/opening.mp4"
