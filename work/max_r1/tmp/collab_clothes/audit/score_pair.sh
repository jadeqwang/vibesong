#!/bin/bash
# usage: score_pair.sh TAG...  -> audit/out/TAG/scores_head.json (head metric on the scored renders; GPU gated + locked)
D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes
for T in "$@"; do
  cd /home/jade/Documents/vibesong/work/max_r1 && /home/jade/Documents/vibesong/tools/collab/gpu_yield.sh flock /tmp/vibesong-gpu.lock .venv/bin/python $D/audit/xmc_score.py $D/audit/out/$T/scored $D/audit/out/$T/scores_head.json 2>&1 | grep -vE "^W0|^I0|INFO|WARN|^E0|third_party|===" | tail -16
  echo "SCORE_DONE $T"
done
