#!/usr/bin/env bash
# concepts r12 lookdev set: render the battle window on the playthru runner (one GPU-lock hold) -> godot/out/<tag>/f*.png + <tag>.mp4
#   bakeoff/concepts_r12/render_set.sh <tag> [runner args, e.g. --from 113.6 --to 116.9 --eraser 1 --shots 115.0,116.0]
# Run tools/make_run.py first (bug configs pick the stationery glbs when they exist).
set -e; cd "$(dirname "$0")/godot"; TAG=$1; shift
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
OUT=out/$TAG; rm -rf $OUT; mkdir -p $OUT
FROM=$(python3 -c "import json,sys;a=sys.argv[1:];print(a[a.index('--from')+1] if '--from' in a else json.load(open('run.json'))['clock']['from'])" "$@")
T0=$(date +%s)
flock /tmp/vibesong-gpu.lock timeout 1800 $G --position 7680,2160 --path . --write-movie $OUT/f.png --fixed-fps 30 -- --run run.json "$@" > $OUT/render.log 2>&1 || echo "godot exit $?"
echo "$TAG godot $(( $(date +%s) - T0 )) s; errors: $(grep -c 'SCRIPT ERROR\|SHADER ERROR' $OUT/render.log)"
N=$(ls $OUT | grep -c '^f.*png$' || true)
[ "$N" -gt 0 ] && ffmpeg -loglevel error -y -framerate 30 -i $OUT/f%08d.png -ss $FROM -i "$SONG" -map 0:v -map 1:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest $OUT/$TAG.mp4 && echo "$TAG -> $OUT/$TAG.mp4 ($N frames)"
