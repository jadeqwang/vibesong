#!/usr/bin/env bash
# Godot render of the turn join overlap (copy of bakeoff/godot_look/render_look.sh with the range of world/ = 81.30-83.00):
# usage: render_join.sh <tag> [extra look args] -> out/<tag>/show/f%04d.png (+ m%04d hero masks) + out/<tag>/show.mp4 (song from 81.3)
set -e; cd "$(dirname "$0")"; TAG=${1:-j1}; shift || true
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
GARGS=$(python3 -c "import json;print(json.load(open('look/presets_v7_snapshot.json'))['v7']['gargs'])")
NF=${NF:-51}; SS=${SS:-81.3}
for CAM in ${CAMS:-show}; do
  rm -rf out/$TAG/$CAM; mkdir -p out/$TAG
  T0=$(date +%s); $G --path . --fixed-fps 240 -- --cam $CAM --out out/$TAG --frames 0:$NF "$@" $GARGS > out/$TAG/render_$CAM.log 2>&1; echo "$CAM godot $(( $(date +%s) - T0 )) s"
  ffmpeg -loglevel error -y -framerate 30 -i out/$TAG/$CAM/f%04d.png -ss $SS -t $(python3 -c "print($NF/30)") -i "$SONG" -map 0:v -map 1:a -frames:v $NF -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest out/$TAG/$CAM.mp4
  echo "$CAM done"
done
