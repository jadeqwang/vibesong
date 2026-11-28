#!/usr/bin/env bash
# engine_gltf QA: dump (engine ?gltf=v1, 120 Hz) -> bakeoff/qa/check.py (read-only use) -> out/dev/engine_gltf/qa/<tag>.{md,json} + compare vs Godot v2
# usage: qa.sh <tag> [extra url query]
set -e; ENG=/home/jade/Documents/vibesong/engine; PY=$ENG/../.venv/bin/python; Q=$ENG/../bakeoff/qa; O=$ENG/out/dev/engine_gltf/qa; TAG=${1:-v1}
cd $ENG; export TMPDIR=$ENG/out/dev/tmp; mkdir -p $O
node tools/gltf_cast/dump_gltf.mjs --out $O/$TAG.pose.json.gz --config engine_gltf_$TAG --q "&cast=r10&pants=v1&walk=mix&phys=r15&gltf=${GV:-v1}$2" > $O/$TAG.dump.log 2>&1; tail -1 $O/$TAG.dump.log
$PY $Q/check.py $O/$TAG.pose.json.gz --to 86.38 --out $O/$TAG | tail -1
$PY $Q/check.py --compare $Q/out/godot_v2.json $O/$TAG.json --out $O/cmp_godot_v2_$TAG | tail -1
sed -n '/## Summary/,/^| prop/p' $O/$TAG.md | head -20
