#!/bin/bash
# xcc29+ boot/jeans variant test: recipe_mb2 (env passed through) + 4 body shots (look + flat ID) + legboot overlay. usage: vt.sh TAG
set -e; cd "$(dirname "$0")"; T=$1
./recipe_mb2.sh $T > vt_$T.log 2>&1
./rend.sh build/$T.glb male/shots_${SHOTS:-body4}_mbb20${SL:-L}.json r_${T}b look_mbb20n5.json >> vt_$T.log 2>&1
./rend.sh build/$T.glb male/shots_body4_mbb20${SL:-L}.json r_${T}id build/look_idlegs.json >> vt_$T.log 2>&1
../../.venv/bin/python dock/legboot.py r_${T}b r_${T}id $T | grep BOOT
