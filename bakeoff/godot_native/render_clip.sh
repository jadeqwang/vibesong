#!/usr/bin/env bash
# Full show-cam clip 81.4-86.367 (150 frames x 8 sub-frames, 960x540) with native_main: render_clip.sh <tag> [native_main args]
#   oracle world: render_clip.sh o1        native world: render_clip.sh n1 --native all --oracle 0   -> out/<tag>/show/f%04d.png + show.mp4
#   default = native world + native behaviour (--native all --bhv native); NATIVE= render_clip.sh o1 for the old oracle path
# GPU lock /tmp/vibesong-gpu.lock (shared 3090); ~16 min.
set -e; cd "$(dirname "$0")"; TAG=$1; shift
# Default (Jade 2026-12-02): native Godot world + behaviour. Old engine-replay path: NATIVE= ./render_clip.sh ...
NATIVE=${NATIVE-"--native all --bhv native"}
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
GARGS=$(python3 -c "import json,sys;print(json.load(open('look/presets_v7_snapshot.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v8}")   # (v8) PRESET=v8 -> v7 + --feet blend
mkdir -p out/$TAG; T0=$(date +%s)
flock /tmp/vibesong-gpu.lock $G --position 7680,2160 --path . --fixed-fps 240 -- --cam show --out out/$TAG --frames ${FRAMES:-0:150} $NATIVE "$@" $GARGS > out/$TAG/render_show.log 2>&1
echo "$TAG godot $(( $(date +%s) - T0 )) s"
ffmpeg -loglevel error -y -framerate 30 -i out/$TAG/show/f%04d.png -ss 81.4 -t 5.0 -i "$SONG" -map 0:v -map 1:a -frames:v 150 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest out/$TAG/show.mp4
