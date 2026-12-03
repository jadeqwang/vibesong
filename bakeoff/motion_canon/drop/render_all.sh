#!/usr/bin/env bash
# all four drop comparison clips (bench close-up + native drop shot, current vs canonical)
cd "$(dirname "$0")/.."; PT=~/Documents/playthru
for t in cur rec; do
  PLAYTHRU_GODOT=$PWD/tools/godotw.sh timeout 900 flock /tmp/vibesong-gpu.lock $PT/godot/tools/render.sh --path godot --out out/rb2_drop_$t --cams front --from 86.4 --to 88.033 --fps 30 --resolution 960x540 --preroll 0.4 --audio "/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3" -- --run $PWD/godot/run_drop_$t.json --from 86.4 --to 88.033 > /dev/null 2>&1
  echo bench $t done
done
rm -rf out/drop_cur out/drop_rec out/drop_cur.mp4 out/drop_rec.mp4
timeout 1500 drop/render_drop.sh cur ../motion_canon/drop/cur_cast; timeout 1500 drop/render_drop.sh rec ../motion_canon/drop/cast
