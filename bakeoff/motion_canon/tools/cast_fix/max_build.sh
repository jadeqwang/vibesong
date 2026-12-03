#!/usr/bin/env bash
# cast_fix mc2 (Max): tools/build_cand.sh with tools/cast_fix/max_cfg.py run between make_cfg and the dump (same steps otherwise).
#   tools/cast_fix/max_build.sh <cand> <set.json> [max_cfg args...]
set -e; cd "$(dirname "$0")/../.."; C=$1; SET=$2; shift 2; H=max; SEQ=seq_demo.json; PY=/home/jade/Documents/vibesong/.venv/bin/python; PT=~/Documents/playthru
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
$PY $PT/motion/loco_compose.py --set $SET --seq $SEQ --out-take takes/$C.json --out-tm takes/$C.tm.json > out/$C.compose.log
$PY $PT/motion/retarget.py --char ../common/characters/$H.glb --take takes/$C.json --timemap takes/$C.tm.json --song --out anim/$C.glb --clip $C --align none > out/$C.retarget.log 2>&1
$PY tools/make_cfg.py $C $H
$PY tools/cast_fix/max_cfg.py $C "$@"
cd godot; flock /tmp/vibesong-gpu.lock timeout 900 $G --headless --path . --fixed-fps 120 -- --run run_$C.json --fps 120 --dump ../out/$C.pose.json --surf_every 8 > ../out/$C.dump.log 2>&1; cd ..
grep -E "SCRIPT ERROR|Parse Error|ERROR" out/$C.dump.log | head -5 || true
grep -E "elbow hinge|strap taut" out/$C.dump.log || true
$PY $PT/qa/run.py out/$C.pose.json --project /home/jade/Documents/vibesong --out out/qa_$C > /dev/null 2>&1 || true
grep -E "^\| (b self|c feet|d pops|f angles)" out/qa_$C.md; grep -E "^- feet" out/qa_$C.md | cut -c1-300
