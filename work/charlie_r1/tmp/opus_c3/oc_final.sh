#!/bin/bash
# Final gates for oc01 (body) and oc02 (head tag): views, portraits, scorer, pixel/face proofs, Jolt + ROM.
set -u
cd "$(dirname "$0")"; P=../../.venv/bin/python
./ac1_romcheck.sh oc01 > tmp/oc01_jolt.log 2>&1
./oc_gates.sh oc01; ./oc_gates.sh oc02
./ac_score.sh oc01 > oc01_scores.log 2>&1
./ac_score.sh oc02 > oc02_scores.log 2>&1
$P ac_pix.py oc01 ac18 > oc01_pixel.log; $P ac_pix.py oc01 xcc_mbb20x >> oc01_pixel.log
$P ac_pix.py oc02 xcc_mbb20x > oc02_pixel.log
$P scripts/oc_faceproof.py oc02 oc01 > oc02_faceproof.log
./rend_oc.sh build/oc01.glb build/oc01_romshots.json r_oc01rom > tmp/r_rom.log 2>&1; $P ac1_romsheet.py oc01 > oc01_rom.log
echo FINAL_DONE
