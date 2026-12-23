#!/usr/bin/env bash
# Renders the prologue's opening cut and turns it into a small video in the home folder (opening.mp4).
#   bash Cloud/render-opening.sh            # 1280x720, a quick look
#   bash Cloud/render-opening.sh Final      # 1920x1080, the one to show
set -uo pipefail
exec < /dev/null                                    # nothing here may wait for the keyboard
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UE_ROOT="${UE_ROOT:-$HOME/workspace/UnrealEngine}"
OUT="${HERE}/Renders/opening"
CFG="Cfg_${1:-Draft}"; [ "${CFG}" = Cfg_Final ] && { W=1920; H=1080; F=44; } || { W=1280; H=720; F=30; }
rm -rf "${OUT}"; mkdir -p "${OUT}"
timeout "${FH_TIMEOUT:-2400}" "${UE_ROOT}/Engine/Binaries/Linux/UnrealEditor" "${HERE}/FiveHearts.uproject" /Game/Maps/Prologue_Plaza -game \
  -LevelSequence="/Game/Prologue/Seq_Opening.Seq_Opening" -MoviePipelineConfig="/Game/Prologue/${CFG}.${CFG}" \
  -RenderOffscreen -unattended -nosplash -nosound -notexturestreaming -windowed -resx=${W} -resy=${H} \
  -dpcvars="r.RDG.AsyncCompute=0,r.Lumen.HardwareRayTracing=0,r.LumenScene.Lighting.AsyncCompute=0,r.Nanite=0" \
  -stdout -FullStdOutLogOutput > "${HOME}/render-opening.log" 2>&1
echo "ended with code $?, $(ls "${OUT}" | wc -l) frames"
grep -E 'LogMovieRenderPipeline: (Error|Warning)|Fatal|DEVICE_LOST' "${HOME}/render-opening.log" | cut -c1-200 | tail -5
PY="${HOME}/workspace/blender-env/bin/python"
"${PY}" "${HERE}/Scripts/opening_sound.py" "${HOME}/opening.wav"
FONT="$(fc-match -f '%{file}' 'DejaVu Serif' 2>/dev/null)"
CARD="fade=t=in:st=0:d=1.6,fade=t=out:st=56:d=1"
[ -f "${FONT}" ] && CARD="fade=t=in:st=0:d=1.6,drawtext=fontfile=${FONT}:text='Mahanagar. A thousand years ago.':fontsize=${F}:fontcolor=0xF0E8DC:x=(w-tw)/2:y=h*0.80:alpha='if(lt(t,2.2),0,if(lt(t,3.2),t-2.2,if(lt(t,6.4),1,if(lt(t,7.4),7.4-t,0))))',fade=t=out:st=56:d=1"
if [ -n "$(ls -A "${OUT}")" ]; then
  SEQ="$(mktemp -d)"; I=0                                 # number the frames from zero, whatever Unreal called them
  for F in $(ls "${OUT}"/*.jp*g | sort -V); do ln -s "${F}" "${SEQ}/$(printf %05d "${I}").jpg"; I=$((I + 1)); done
  ffmpeg -v error -y -framerate 24 -i "${SEQ}/%05d.jpg" -i "${HOME}/opening.wav" -vf "${CARD}" -c:v libx264 -crf 21 -pix_fmt yuv420p \
    -c:a aac -b:a 160k -shortest -movflags +faststart "${HOME}/opening.mp4"
  ffmpeg -v error -y -i "${HOME}/opening.mp4" -vf "fps=16/57,scale=320:-1,tile=4x4" -frames:v 1 -q:v 2 "${HOME}/opening-sheet.jpg"      # sixteen frames to check it by
  ls -la "${HOME}/opening.mp4"
fi
