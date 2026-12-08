#!/bin/bash
# xmgf head proof for build/TAG.glb: scored (xmc_look) + scored_id renders -> unmasked + masked head metric cells -> pixel proof vs bare xmn10.
# usage: proof.sh TAG   (log: audit/proof_TAG.log)
D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; N=$D/guitar_fable; T=$1; PY=$D/../../.venv/bin/python; GY=/home/jade/Documents/vibesong/tools/collab/gpu_yield.sh
cd $N; O=$N/audit/out/$T; mkdir -p $O/scored $O/scored_id
$GY $D/godot_xmc/render.sh build/$T.glb $D/audit/scored.json $O/scored $D/audit/xmc_look.json | tail -1
$GY $D/godot_xmc/render.sh build/$T.glb $D/audit/scored.json $O/scored_id $D/audit/xmc_look_id.json | tail -1
cd /home/jade/Documents/vibesong/work/max_r1
$GY flock /tmp/vibesong-gpu.lock .venv/bin/python $D/audit/xmc_score.py $O/scored $O/scores_head.json 2>&1 | grep -vE "^W0|^I0|INFO|WARN|^E0|third_party|===" | tail -4
$PY $D/audit/xmc_cells.py $O/scores_head.json | tail -1
$GY flock /tmp/vibesong-gpu.lock .venv/bin/python $D/audit/xmc_score_masked.py $O/scored $O/scores_head_masked.json $O/scored_id 2>&1 | grep -vE "^W0|^I0|INFO|WARN|^E0|third_party|===" | tail -4
$PY $D/audit/xmc_cells.py $O/scores_head_masked.json | tail -1
$PY $D/audit/xmc_headproof.py $O/scored $O/scored_id $D/neck_fable/audit/out/xmn10/scored $N/audit/${T}_headproof_pixels.json | tail -6
$PY $D/audit/xmc_maxdiff.py $D/audit/out/xmc90/scored $O/scored $N/audit/${T}_scored_diff_xmc90.json | tail -16
echo PROOF_DONE $T
