#!/bin/bash
# merge audit: TAG GLB (vs ah10c baseline). scored set = scored_xmn20 (Astra's head frame), id render, cells, masked cells, head proof vs ah10c, ROM
D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; T=$1; G=$2; cd $D; PY=../../.venv/bin/python
export XMC_LOOK=$D/audit/xmc_look.json
[ -d audit/out/ah10c/scored_xmn20 ] || ./audit/run_audit.sh ah10c $D/merge/ah10c.glb scored_xmn20 | grep AUDIT
./audit/run_audit.sh $T $G scored_xmn20 rom_x63 | grep AUDIT
XMC_LOOK=$D/audit/xmc_look_id.json ./audit/run_audit.sh ${T}id $G scored_xmn20 | grep AUDIT
rm -rf audit/out/$T/scored_id && mv audit/out/${T}id/scored_xmn20 audit/out/$T/scored_id && rmdir audit/out/${T}id
rm -rf audit/out/$T/scored && cp -r audit/out/$T/scored_xmn20 audit/out/$T/scored
./audit/score_pair.sh $T | tail -1; $PY audit/xmc_cells.py audit/out/$T/scores_head.json | tail -1
./audit/score_masked.sh $T | tail -2; $PY audit/xmc_cells.py audit/out/$T/scores_head_masked.json | tail -1
$PY audit/xmc_headproof.py audit/out/$T/scored audit/out/$T/scored_id audit/out/ah10c/scored_xmn20 audit/${T}_headproof_pixels.json
echo FULL_AUDIT_DONE $T
