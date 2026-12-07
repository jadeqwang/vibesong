#!/bin/bash
# head proof + body renders for TAG: scored renders -> maxdiff vs r24x1 and xmc55 -> head metric -> cells. logs to audit/proof_TAG.log
D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; N=$D/neck_fable; T=$1; PY=$D/../../.venv/bin/python
cd $N; ./render.sh $T build/$T.glb $D/audit/scored.json | tail -1
./render.sh $T build/$T.glb $D/audit/body_x55.json | tail -1
$PY $D/audit/xmc_maxdiff.py $D/audit/out/r24x1/scored $N/audit/out/$T/scored $N/audit/${T}_scored_diff_r24x1.json | tail -20
$PY $D/audit/xmc_maxdiff.py $D/audit/out/xmc55/scored $N/audit/out/$T/scored $N/audit/${T}_scored_diff_xmc55.json | tail -20
cd /home/jade/Documents/vibesong/work/max_r1 && /home/jade/Documents/vibesong/tools/collab/gpu_yield.sh flock /tmp/vibesong-gpu.lock .venv/bin/python $D/audit/xmc_score.py $N/audit/out/$T/scored $N/audit/out/$T/scores_head.json 2>&1 | grep -vE "^W0|^I0|INFO|WARN|^E0|third_party|===" | tail -16
$PY $D/audit/xmc_cells.py $N/audit/out/$T/scores_head.json
echo PROOF_DONE $T
