#!/bin/bash
cd "$(dirname "$0")"
./rend.sh build/xcc29.glb male/shots_jc_mbb20L15a.json r_xcc29 look_mbb20n5.json > rend_xcc29.log 2>&1; echo JC_DONE
./rend.sh build/xcc29.glb male/shots_body4_mbb20L15a.json r_xcc29id build/look_idprox.json >> rend_xcc29.log 2>&1; echo ID_DONE
./garmproof.sh xcc29g build/xcc29.glb look_mbb20n5.json xcc_mbb20x > garmproof_xcc29.log 2>&1; echo GP_EXIT $?
