#!/usr/bin/env bash
# motion_canon bench: one candidate locomotion set on one hero -> take -> glb -> configs -> headless dump + QA [-> 540p render].
#   tools/build_cand.sh <cand> <hero> <set.json> [seq.json] [render]
set -e; cd "$(dirname "$0")/.."; C=$1; H=$2; SET=$3; SEQ=${4:-seq_demo.json}; PY=/home/jade/Documents/vibesong/.venv/bin/python; PT=~/Documents/playthru
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
$PY $PT/motion/loco_compose.py --set $SET --seq $SEQ --out-take takes/$C.json --out-tm takes/$C.tm.json > out/$C.compose.log; cat out/$C.compose.log | cut -c1-260
$PY $PT/motion/retarget.py --char ../common/characters/$H.glb --take takes/$C.json --timemap takes/$C.tm.json --song --out anim/$C.glb --clip $C --align none > out/$C.retarget.log 2>&1
$PY tools/make_cfg.py $C $H
cd godot; timeout 600 $G --headless --path . --fixed-fps 120 -- --run run_$C.json --fps 120 --dump ../out/$C.pose.json --surf_every 8 > ../out/$C.dump.log 2>&1; cd ..
grep -E "SCRIPT ERROR|Parse Error" out/$C.dump.log | head -3 || true
$PY $PT/qa/run.py out/$C.pose.json --project /home/jade/Documents/vibesong --out out/qa_$C > /dev/null 2>&1 || true
grep -E "^\| (b self|c feet|d pops|f angles)" out/qa_$C.md; grep -E "^- feet" out/qa_$C.md | cut -c1-300
if [ "$5" = render ]; then
  FROM=$($PY -c "import json;print(json.load(open('godot/run_$C.json'))['clock']['from'])"); TO=$($PY -c "import json;print(json.load(open('godot/run_$C.json'))['clock']['to'])")
  PLAYTHRU_GODOT=$PWD/tools/godotw.sh flock /tmp/vibesong-gpu.lock $PT/godot/tools/render.sh --path godot --out out/r_$C --cams bench \
     --from $FROM --to $TO --fps 30 --resolution 960x540 --audio "/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3" -- --run $PWD/godot/run_$C.json --from $FROM --to $TO
  ls -la out/r_$C/bench.mp4
fi
