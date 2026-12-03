#!/usr/bin/env bash
# cast_fix mc2: Charlie hands-in-pockets candidate = build_cand.sh (take, retarget on the upright-calibrated charlie.glb, configs)
# + charlie_cfg.py (pocket reach layers in cast/<cand>.json) + re-dump + playthru QA + pocket QA [+ render].
#   tools/cast_fix/charlie_pockets.sh <cand> <set.json> [pocket_beats] [render]
set -e; cd "$(dirname "$0")/../.."; C=$1; SET=$2; PB=${3:-224-236,244-253}; PY=/home/jade/Documents/vibesong/.venv/bin/python; PT=~/Documents/playthru
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
[ -n "$SKIP_BUILD" ] || tools/build_cand.sh $C charlie $SET seq_demo.json
$PY tools/cast_fix/charlie_cfg.py $C --pocket_beats $PB $CFG_ARGS
cd godot; timeout 600 $G --headless --path . --fixed-fps 120 -- --run run_$C.json --fps 120 --dump ../out/$C.pose.json --surf_every 8 > ../out/$C.dump.log 2>&1; cd ..
grep -E "SCRIPT ERROR|Parse Error" out/$C.dump.log | head -3 || true
$PY $PT/qa/run.py out/$C.pose.json --project /home/jade/Documents/vibesong --out out/qa_$C > /dev/null 2>&1 || true
grep -E "^\| (b self|c feet|d pops|f angles)" out/qa_$C.md; grep -E "^- feet" out/qa_$C.md | cut -c1-300
$PY tools/cast_fix/pocket_qa.py $C || true
if [ "$4" = render ]; then tools/render_cand.sh $C; ls -la out/r_$C/bench.mp4; fi
