#!/usr/bin/env bash
# Runs a Python script inside Unreal without opening a window, and prints only what matters.
#   bash Cloud/unreal-python.sh Scripts/unreal/build_prologue.py
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCRIPT="$(realpath "${1:?Usage: bash Cloud/unreal-python.sh path/to/script.py}")"
UE_ROOT="${UE_ROOT:-$HOME/workspace/UnrealEngine}"
LOG="$HOME/unreal-$(basename "${SCRIPT}" .py).log"
# The full editor, not a commandlet: building levels needs the level editor. It closes when the script ends.
"${UE_ROOT}/Engine/Binaries/Linux/UnrealEditor" "${HERE}/FiveHearts.uproject" -ExecutePythonScript="${SCRIPT}" \
  -dpcvars="r.Nanite=0" -unattended -nosplash -nosound -RenderOffscreen -stdout -FullStdOutLogOutput > "${LOG}" 2>&1
CODE=$?
grep -E 'FH: |LogPython: Error|Traceback|File ".*Scripts|Error: .*(rror|ailed)|Fatal|Material.*failed' "${LOG}" | sed -E 's/^\[[^]]*\]\[ *[0-9]*\]//' | cut -c1-230 | tail -"${LINES_MAX:-60}"
echo "finished with code ${CODE}; the full log is ${LOG}"
