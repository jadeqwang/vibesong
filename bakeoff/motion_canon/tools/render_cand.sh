#!/usr/bin/env bash
# render one bench candidate at 960x540 30 fps with the song (GPU lock taken here; render.sh itself does not lock)
set -e; cd "$(dirname "$0")/.."; C=$1; FROM=${2:-94.204}; TO=${3:-105.6}; PT=~/Documents/playthru
PLAYTHRU_GODOT=$PWD/tools/godotw.sh flock /tmp/vibesong-gpu.lock $PT/godot/tools/render.sh --path godot --out out/r_$C --cams bench --from $FROM --to $TO \
  --fps 30 --resolution 960x540 --audio "/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3" -- --run $PWD/godot/run_$C.json --from $FROM --to $TO > /dev/null
grep -c "SCRIPT ERROR" out/r_$C/render_bench.log || true
rm -rf out/r_$C/fr_bench
