#!/usr/bin/env bash
# render the drop's first stretch (export frames 0:50 = 86.4-88.033, show camera) in the native Godot drop world with a given smooth cast dir
#   drop/render_drop.sh <tag> <cast_dir_abs>      -> out/drop_<tag>/show/f*.png + out/drop_<tag>.mp4 (song from 86.4)
set -e; cd "$(dirname "$0")/../.."; TAG=$1; CAST=$2; M=$PWD; GN=/home/jade/Documents/vibesong/bakeoff/godot_native
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64; SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
GARGS=$(python3 -c "import json,sys;print(json.load(open('$GN/look/presets_v7_snapshot.json'))['v8']['gargs'])")
mkdir -p natural/out/drop_$TAG; cd $GN
flock /tmp/vibesong-gpu.lock $G --position 7680,2160 --path . --fixed-fps 240 -- --cam show --out ../motion_canon/natural/out/drop_$TAG --frames 0:50 \
  --world ../drop_oracle/world --oracle_map out/oracle_map_drop.json --native all --bhv native --drop_heroes smooth --smooth_cast $CAST $GARGS > $M/natural/out/drop_$TAG/render.log 2>&1
cd $M; grep -c "SCRIPT ERROR" natural/out/drop_$TAG/render.log || true
ffmpeg -loglevel error -y -framerate 30 -i natural/out/drop_$TAG/show/f%04d.png -ss 86.4 -t 1.667 -i "$SONG" -map 0:v -map 1:a -vf scale=960:540 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest natural/out/drop_$TAG.mp4
echo natural/out/drop_$TAG.mp4
