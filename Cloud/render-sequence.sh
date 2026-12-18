#!/usr/bin/env bash
# Renders a Level Sequence with Movie Render Queue, with no screen attached.
#
# Usage:
#   bash Cloud/render-sequence.sh MAP SEQUENCE CONFIG
# Example:
#   bash Cloud/render-sequence.sh /Game/Maps/Ch01_Desert \
#     /Game/Cinematics/Ch01_Closeup_01.Ch01_Closeup_01 \
#     /Game/Cinematics/Presets/Final_1080p.Final_1080p
#
# SEQUENCE is a Level Sequence asset and CONFIG a Movie Render Queue preset
# (right-click the asset > Copy Reference gives the path).
# Output goes wherever the preset says, usually Saved/MovieRenders.
set -euo pipefail

MAP="${1:?Usage: render-sequence.sh MAP SEQUENCE CONFIG}"
SEQUENCE="${2:?Usage: render-sequence.sh MAP SEQUENCE CONFIG}"
CONFIG="${3:?Usage: render-sequence.sh MAP SEQUENCE CONFIG}"
PROJECT="${PROJECT:-$(cd "$(dirname "$0")/.." && pwd)/FiveHearts.uproject}"
: "${UE_ROOT:?Set UE_ROOT first (Cloud/install-unreal.sh adds it to ~/.bashrc)}"

"${UE_ROOT}/Engine/Binaries/Linux/UnrealEditor" "${PROJECT}" "${MAP}" \
  -game \
  -LevelSequence="${SEQUENCE}" \
  -MoviePipelineConfig="${CONFIG}" \
  -windowed -resx=1920 -resy=1080 \
  -notexturestreaming \
  -RenderOffscreen \
  -log
