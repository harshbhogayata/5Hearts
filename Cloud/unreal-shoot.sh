#!/usr/bin/env bash
# Renders stills of the prologue level on the GPU, with no window. Pictures go to Renders/unreal/.
#   bash Cloud/unreal-shoot.sh                      # all cameras
#   FH_CAMS=Cam_A1 FH_RES=1280x720 bash Cloud/unreal-shoot.sh
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UE_ROOT="${UE_ROOT:-$HOME/workspace/UnrealEngine}"
LOG="$HOME/unreal-shoot.log"
timeout "${FH_TIMEOUT:-1500}" "${UE_ROOT}/Engine/Binaries/Linux/UnrealEditor" "${HERE}/FiveHearts.uproject" \
  -ExecCmds="py ${HERE}/Scripts/unreal/shoot.py" -RenderOffscreen -unattended -nosplash -nosound \
  -dpcvars="${FH_CVARS:-r.RDG.AsyncCompute=0,r.Lumen.HardwareRayTracing=0,r.LumenScene.Lighting.AsyncCompute=0}" \
  -ResX=1920 -ResY=1080 -stdout -FullStdOutLogOutput > "${LOG}" 2>&1
CODE=$?
grep -E 'FH: |LogPython: Error|Traceback|Fatal|Failed to compile Material|LogShaderCompilers: Error' "${LOG}" | sed -E 's/^\[[^]]*\]\[ *[0-9]*\]//' | cut -c1-230 | tail -30
echo "finished with code ${CODE}; the full log is ${LOG}"
ls -la "${HERE}/Renders/unreal" 2>/dev/null
