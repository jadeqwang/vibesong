#!/usr/bin/env bash
# side by side (1920x540) of two 960x540 review clips with labels + the first clip's audio:  tools/sbs.sh A.mp4 B.mp4 OUT.mp4 "label A" "label B"
set -e; A=$1; B=$2; O=$3; LA=${4:-current}; LB=${5:-canonical}
ffmpeg -loglevel error -y -i "$A" -i "$B" -filter_complex "[0:v]scale=960:540,drawtext=text='$LA':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[a];[1:v]scale=960:540,drawtext=text='$LB':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[b];[a][b]hstack=2[v]" \
  -map "[v]" -map 0:a? -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest "$O"
echo "$O $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$O") s"
