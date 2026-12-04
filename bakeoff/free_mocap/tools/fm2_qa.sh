#!/usr/bin/env bash
# free_mocap round 2 review cast: plan -> motion_sources -> make_cast (CAST_OUT) -> headless cast dump (no GPU) -> v2 contacts.
#   tools/fm2_qa.sh <cast dir> <plan.json> <tag> [from] [to]
set -e; cd "$(dirname "$0")/.."; F=$PWD; CD=$1; PLAN=$2; TAG=$3; A=${4:-94.3}; B=${5:-107.15}; PY=/home/jade/Documents/vibesong/.venv/bin/python
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64; GN=/home/jade/Documents/vibesong/bakeoff/godot_native
$PY tools/fm2_cast.py $CD $PLAN > out/qa/$TAG.plan.txt
(cd ../act3_cast && CAST_OUT=$CD MOTION_SOURCES=$PWD/$CD/motion_sources.json $PY tools/make_cast.py > $F/out/qa/$TAG.make_cast.txt 2>&1)
cd $GN && timeout 1500 $G --headless --path . res://tools/act3_cast_dump.tscn -- --cast ../act3_cast/$CD --from $A --to $B --dump ../free_mocap/out/qa/$TAG.pose.json --props_out ../free_mocap/out/qa/$TAG.props.json > $F/out/qa/$TAG.log 2>&1
grep -E "SCRIPT ERROR" $F/out/qa/$TAG.log | head -5 || true
cd $F/../act3_cast && $PY tools/v2_contacts.py $F/out/qa/$TAG 2>&1 | tail -20
