#!/usr/bin/env bash
# act3 smooth cast: configs for all segments (tools/make_cast.py) + headless 120 Hz QA dump of the cast + playthru qa/run.py.
#   tools/build_cast.sh [qa_tag] [from] [to]
set -e; cd "$(dirname "$0")/.."; TAG=${1:-drop}; PY=/home/jade/Documents/vibesong/.venv/bin/python; PT=~/Documents/playthru
$PY tools/make_cast.py
cd ../godot_native; G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64; mkdir -p out/act3_cast
timeout 1500 $G --headless --path . res://tools/act3_cast_dump.tscn -- --cast ../act3_cast/cast --from ${2:-86.392} --to ${3:-93.0} --dump out/act3_cast/$TAG.pose.json > out/act3_cast/$TAG.log 2>&1
grep -E "SCRIPT ERROR|ERROR" out/act3_cast/$TAG.log | head -5
$PY $PT/qa/run.py out/act3_cast/$TAG.pose.json --project /home/jade/Documents/vibesong --out out/act3_cast/qa_$TAG > /dev/null 2>&1 || true
grep -E "^\| (c feet|d pops)" out/act3_cast/qa_$TAG.md; grep -E "  - (FAIL|WARN) t" out/act3_cast/qa_$TAG.md | head -12
