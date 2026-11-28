#!/usr/bin/env bash
# Godot look-test render: show + trio cams 81.4-86.367 (150 frames, 960x540, 30 fps, 8 sub-frames x 0.33 shutter = the engine's
# --mblur 8 --shutter 0.33), muxed with the song.   usage: render_look.sh <tag> [extra look args]  -> out/<tag>/{show,trio}.mp4
set -e; cd "$(dirname "$0")"; TAG=${1:-l1}; shift || true
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
GARGS=$(python3 -c "import json;print(json.load(open('look/presets_v7_snapshot.json'))['v7']['gargs'])")
for CAM in ${CAMS:-show trio}; do
  rm -rf out/$TAG/$CAM; mkdir -p out/$TAG
  T0=$(date +%s); $G --path . --fixed-fps 240 -- --cam $CAM --out out/$TAG --frames ${FRAMES:-0:150} "$@" $GARGS > out/$TAG/render_$CAM.log 2>&1; echo "$CAM godot $(( $(date +%s) - T0 )) s"
  ffmpeg -loglevel error -y -framerate 30 -i out/$TAG/$CAM/f%04d.png -ss 81.4 -t 5.0 -i "$SONG" -map 0:v -map 1:a -frames:v 150 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest out/$TAG/$CAM.mp4
  echo "$CAM done"
done
