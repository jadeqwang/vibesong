#!/usr/bin/env bash
# act3 smooth cast, verse 2 QA (native_verse2_cast.md): headless 120 Hz dump of cast/ over [from, to] (+ hand-prop / palm props) ->
# playthru qa/run.py + tools/v2_contacts.py.   tools/qa_v2.sh <tag> [from=94.2333] [to=107.15]   (takes the GPU lock itself)
set -e; cd "$(dirname "$0")/../../godot_native"; TAG=$1; PY=/home/jade/Documents/vibesong/.venv/bin/python; PT=~/Documents/playthru
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64; mkdir -p out/act3_cast
flock /tmp/vibesong-gpu.lock timeout 1500 $G --headless --path . res://tools/act3_cast_dump.tscn -- --cast ../act3_cast/cast --from ${2:-94.2333} --to ${3:-107.15} --dump out/act3_cast/$TAG.pose.json --props_out out/act3_cast/$TAG.props.json > out/act3_cast/$TAG.log 2>&1 || true
grep -E "SCRIPT ERROR|ERROR" out/act3_cast/$TAG.log | head -5
$PY $PT/qa/run.py out/act3_cast/$TAG.pose.json --project /home/jade/Documents/vibesong --out out/act3_cast/qa_$TAG > /dev/null 2>&1 || true
grep -E "^\| (c feet|d pops)" out/act3_cast/qa_$TAG.md; grep -E "  - (FAIL|WARN) t" out/act3_cast/qa_$TAG.md | head -14
