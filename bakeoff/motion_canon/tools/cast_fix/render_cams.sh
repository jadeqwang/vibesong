#!/usr/bin/env bash
# bench render with chosen cameras into out/<outdir>: render_cams.sh <cand> <outdir> "<cams>" [from] [to]   (takes the GPU lock)
set -e; cd "$(dirname "$0")/../.."; C=$1; OD=$2; CAMS=$3; FROM=${4:-94.204}; TO=${5:-105.6}; PT=~/Documents/playthru
PLAYTHRU_GODOT=$PWD/tools/godotw.sh flock /tmp/vibesong-gpu.lock $PT/godot/tools/render.sh --path godot --out out/$OD --cams "$CAMS" --from $FROM --to $TO \
  --fps 30 --resolution 960x540 --audio "/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3" -- --run $PWD/godot/run_$C.json --from $FROM --to $TO > /dev/null
rm -rf out/$OD/fr_*; ls out/$OD/*.mp4
