#!/usr/bin/env bash
# cast_fix mc2 (Max): render the "close" shot of a candidate (tools/cast_fix/max_close.py first) at 960x540 with the song -> out/r_<cand>/close.mp4
set -e; cd "$(dirname "$0")/../.."; C=$1; FROM=${2:-94.204}; TO=${3:-105.6}; CAM=${CAM:-close}; PT=~/Documents/playthru
PLAYTHRU_GODOT=$PWD/tools/godotw.sh flock /tmp/vibesong-gpu.lock $PT/godot/tools/render.sh --path godot --out out/r_$C --cams $CAM --from $FROM --to $TO \
  --fps 30 --resolution 960x540 --audio "/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3" -- --run $PWD/godot/run_$C.json --from $FROM --to $TO > /dev/null
grep -c "SCRIPT ERROR" out/r_$C/render_$CAM.log || true
rm -rf out/r_$C/fr_$CAM
