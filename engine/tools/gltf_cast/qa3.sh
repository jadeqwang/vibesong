#!/usr/bin/env bash
# guitar_natural QA: dump ?gltf=$GV -> check.py + arm_report.py -> out/dev/guitar_nat/qa/<tag>.*
set -e; ENG=/home/jade/Documents/vibesong/engine; PY=$ENG/../.venv/bin/python; Q=$ENG/../bakeoff/qa; O=$ENG/out/dev/guitar_nat/qa; TAG=${1:-t1}
cd $ENG; export TMPDIR=$ENG/out/dev/tmp; mkdir -p $O
node tools/gltf_cast/dump_gltf.mjs --out $O/$TAG.pose.json.gz --config guitar_nat_$TAG --q "&cast=r10&pants=v1&walk=mix&phys=r15&gltf=${GV:-v3}$2" > $O/$TAG.dump.log 2>&1; tail -1 $O/$TAG.dump.log; grep -h "v3 \|error" $O/$TAG.dump.log | head
$PY $Q/check.py $O/$TAG.pose.json.gz --to 86.38 --out $O/$TAG | tail -1
$PY $Q/arm_report.py $O/$TAG.pose.json.gz --json $O/${TAG}_arm.json > $O/${TAG}_arm.txt; cat $O/${TAG}_arm.txt
