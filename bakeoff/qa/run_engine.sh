#!/usr/bin/env bash
# bakeoff QA, engine side end to end: raw dumps (both configs) -> bakeoff-pose-v1 -> scene json -> reports (+ side-by-side)
# usage: run_engine.sh [--no-dump]
set -e; Q=/home/jade/Documents/vibesong/bakeoff/qa; PY=/home/jade/Documents/vibesong/.venv/bin/python; cd $Q
[ "$1" = --no-dump ] || $Q/tools/dump_engine.sh
$PY tools/convert_engine.py dumps/raw_current.json.gz dumps/current.pose.json --config current
$PY tools/convert_engine.py dumps/raw_r15_v2.json.gz dumps/r15_v2.pose.json --config r15_v2 --scene ../common/scene_82_86.json --scene-also dumps/current.pose.json
# the bake-off shot ends at the 86.385 cut (act3.drop); the dumps run to 86.6
$PY check.py dumps/current.pose.json --to 86.38 --out out/current
$PY check.py dumps/r15_v2.pose.json --to 86.38 --out out/r15_v2
$PY check.py --compare out/current.json out/r15_v2.json --out out/compare
