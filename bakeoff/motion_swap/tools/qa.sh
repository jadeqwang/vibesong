#!/usr/bin/env bash
# motion swap QA: compose (this unit's motion_sources.json entries) + make_cast + headless 120 Hz cast dump over [from, to] + playthru
# qa/run.py + feet on variable ground + treadmill (cadence vs root travel from the dumped pose) + contacts.
#   tools/qa.sh <tag> [from=86.392] [to=107.15]       (serialised on /tmp/vibesong-ms-cast.lock: compose/make_cast/dump of the shared cast)
# Headless Godot (--headless: dummy renderer, no GPU) is not put on the GPU lock (as act3_cast/tools/build_cast.sh).
set -e; cd "$(dirname "$0")/.."; M=$PWD; TAG=$1; A=${2:-86.392}; B=${3:-107.15}; PY=/home/jade/Documents/vibesong/.venv/bin/python; PT=~/Documents/playthru
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64; GN=/home/jade/Documents/vibesong/bakeoff/godot_native; mkdir -p out/qa
flock /tmp/vibesong-ms-cast.lock bash -c "$PY tools/compose.py > out/qa/$TAG.compose.txt && cd ../act3_cast && $PY tools/make_cast.py > $M/out/qa/$TAG.make_cast.txt 2>&1 && \
  cd $GN && timeout 1500 $G --headless --path . res://tools/act3_cast_dump.tscn -- --cast ../act3_cast/cast --from $A --to $B --dump ../motion_swap/out/qa/$TAG.pose.json --props_out ../motion_swap/out/qa/$TAG.props.json > $M/out/qa/$TAG.log 2>&1; \
  cp ../act3_cast/cast/tm_drop_*.json $M/out/qa/ 2>/dev/null; mkdir -p $M/out/qa/${TAG}_cast && cp ../act3_cast/cast/*.json $M/out/qa/${TAG}_cast/"
grep -E "SCRIPT ERROR|ERROR" out/qa/$TAG.log | head -5 || true
$PY $PT/qa/run.py out/qa/$TAG.pose.json --project /home/jade/Documents/vibesong --out out/qa/qa_$TAG > /dev/null 2>&1 || true
grep -E "^\| (b self|c feet|d pops|f angles)" out/qa/qa_$TAG.md || true; grep -E "  - (FAIL|WARN) t" out/qa/qa_$TAG.md | head -20 || true
$PY tools/treadmill.py out/qa/$TAG.pose.json $A $B > out/qa/$TAG.treadmill.md; cat out/qa/$TAG.treadmill.md
(cd ../act3_cast && $PY tools/v2_feet.py $M/out/qa/$TAG.pose.json $A $B) > out/qa/$TAG.feet.md 2>&1 || true; cat out/qa/$TAG.feet.md
