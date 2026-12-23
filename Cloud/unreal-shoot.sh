#!/usr/bin/env bash
# Renders stills of the prologue level on the GPU, with no window. Pictures go to Renders/unreal/.
#   bash Cloud/unreal-shoot.sh                      # all cameras
#   FH_CAMS=Cam_A1 FH_RES=1280x720 bash Cloud/unreal-shoot.sh
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UE_ROOT="${UE_ROOT:-$HOME/workspace/UnrealEngine}"
LOG="$HOME/unreal-shoot.log"
faults() { sudo dmesg 2>/dev/null | grep -c 'NVRM: Xid'; }
BEFORE="$(faults)"
timeout "${FH_TIMEOUT:-1500}" "${UE_ROOT}/Engine/Binaries/Linux/UnrealEditor" "${HERE}/FiveHearts.uproject" \
  -ExecCmds="py ${HERE}/Scripts/unreal/shoot.py" -RenderOffscreen -unattended -nosplash -nosound \
  -dpcvars="${FH_CVARS:-r.RDG.AsyncCompute=0,r.Lumen.HardwareRayTracing=0,r.LumenScene.Lighting.AsyncCompute=0,r.Nanite=0}" \
  -ResX=1920 -ResY=1080 -stdout -FullStdOutLogOutput > "${LOG}" 2>&1
CODE=$?
grep -E 'FH: |LogPython: Error|Traceback|Fatal|Failed to compile Material|LogShaderCompilers: Error' "${LOG}" | sed -E 's/^\[[^]]*\]\[ *[0-9]*\]//' | cut -c1-230 | tail -30
NEW=$(( $(faults) - BEFORE ))
if [ "${CODE}" -ne 0 ]; then
  echo "CRASHED (code ${CODE}), ${NEW} graphics faults logged. It was busy with:"
  grep -E '\[ +Active\]' "${LOG}" | sed -E 's/.*Active\] +//' | tr '\n' '>' | cut -c1-300; echo
else
  echo "OK, ${NEW} graphics faults logged"
fi
echo "Full log: ${LOG}"
ls -la "${HERE}/Renders/unreal" 2>/dev/null | grep png
exit "${CODE}"
