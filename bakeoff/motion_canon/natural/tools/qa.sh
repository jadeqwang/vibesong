#!/usr/bin/env bash
# natural/tools/qa.sh <cand>: headless 120 Hz pose dump of the bench run (godot/run_nat_<cand>.json, written by render_bench.sh) + playthru QA
cd "$(dirname "$0")/../.."; C=$1; PY=/home/jade/Documents/vibesong/.venv/bin/python; PT=~/Documents/playthru; G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
cd godot; timeout 600 $G --headless --path . --fixed-fps 120 -- --run run_nat_$C.json --fps 120 --dump ../natural/out/$C.pose.json --surf_every 8 > ../natural/out/$C.dump.log 2>&1; cd ..
grep -E "SCRIPT ERROR|Parse Error" natural/out/$C.dump.log | head -3
$PY $PT/qa/run.py natural/out/$C.pose.json --project /home/jade/Documents/vibesong --out natural/out/qa_$C > /dev/null 2>&1
grep -E "^\| (b self|c feet|d pops|e grav|f angles)" natural/out/qa_$C.md
