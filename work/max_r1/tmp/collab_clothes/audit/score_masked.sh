#!/bin/bash
# usage: score_masked.sh TAG  -> audit/out/TAG/scores_head_masked.json (needs audit/out/TAG/scored and audit/out/TAG/scored_id)
D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; T=$1
cd /home/jade/Documents/vibesong/work/max_r1 && /home/jade/Documents/vibesong/tools/collab/gpu_yield.sh flock /tmp/vibesong-gpu.lock .venv/bin/python $D/audit/xmc_score_masked.py $D/audit/out/$T/scored $D/audit/out/$T/scores_head_masked.json $D/audit/out/$T/scored_id 2>&1 | grep -vE "^W0|^I0|INFO|WARN|^E0|third_party|===" | tail -3
echo SCORE_MASKED_DONE $T
