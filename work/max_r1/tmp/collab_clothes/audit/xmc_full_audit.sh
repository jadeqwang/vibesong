#!/bin/bash
# full audit of a candidate: body, feet, turntable, ROM, head scores (unmasked + garment-masked) and pixel head proof. usage: xmc_full_audit.sh TAG
# head shots use audit/scored.json = the same pose set as the bare xmn10 renders (scored_x63 moves the shoulders -> neck-edge diffs).
D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; T=$1; cd $D; PY=../../.venv/bin/python
export XMC_LOOK=$D/audit/xmc_look.json
./audit/run_audit.sh $T $D/build/$T.glb body_x63 feet_x63 turn_x63 rom_x63 scored | grep AUDIT
XMC_LOOK=$D/audit/xmc_look_id.json ./audit/run_audit.sh ${T}id $D/build/$T.glb scored | grep AUDIT
rm -rf audit/out/$T/scored_id && mv audit/out/${T}id/scored audit/out/$T/scored_id && rmdir audit/out/${T}id
./audit/score_pair.sh $T | tail -1; $PY audit/xmc_cells.py audit/out/$T/scores_head.json | tail -1
./audit/score_masked.sh $T | tail -2; $PY audit/xmc_cells.py audit/out/$T/scores_head_masked.json | tail -1
$PY audit/xmc_headproof.py audit/out/$T/scored audit/out/$T/scored_id neck_fable/audit/out/xmn10/scored audit/${T}_headproof_pixels.json
echo FULL_AUDIT_DONE $T
