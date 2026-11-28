#!/usr/bin/env bash
# stills for review: shots.sh <outdir> <times,comma> <cam> [<cam>...]   (windowed on $DISPLAY, 1280x720)
cd "$(dirname "$0")"; G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
OUT=$1; TS=$2; shift 2; mkdir -p "$(dirname $OUT)"
for CAM in "$@"; do
  $G --path . --resolution 1280x720 --fixed-fps 30 -- --cam $CAM --from 81.4 --to 86.4 --preroll 0.2 --shots $TS --shot_dir $OUT ${GARGS:-} > $OUT.$(echo $CAM | tr ':' '_').log 2>&1
done
