#!/usr/bin/env bash
# bakeoff QA: raw engine dumps for both configs (81.4-86.6, joints 120 Hz, meshes/cams 30 fps), then convert to bakeoff-pose-v1.
# usage: dump_engine.sh [current|r15_v2|all]
set -e; Q=/home/jade/Documents/vibesong/bakeoff/qa; ENG=/home/jade/Documents/vibesong/engine; cd $ENG; export TMPDIR=$ENG/out/dev/tmp
declare -A QS=([current]="&cast=r10&pants=v1&walk=mix" [r15_v2]="&cast=r10&pants=v1&walk=mix&phys=r15")
for c in ${1:-current r15_v2}; do [ "$c" = all ] && continue
  timeout 3000 node $Q/tools/dump_engine.mjs --out $Q/dumps/raw_$c.json.gz --q "${QS[$c]}" --from 81.4 --to 86.6 --rate 120 --fps 30 --mblur 8 --shutter 0.33 --npts 5000 > $Q/dumps/raw_$c.log 2>&1
  echo "$c $(tail -1 $Q/dumps/raw_$c.log)"
done
