#!/bin/bash
# Fresh Astra (Codex) session on Max's body. Run inside tmux:
#   tmux new-session -d -s astra-body "bash work/max_r1/astra_body.sh; exec bash"
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp
mkdir -p work/max_r1/tmp/astra_body
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/max_r1/astra_body_prompt.txt)" 2>&1 | tee -a work/max_r1/astra_body.log
echo ASTRA_BODY_EXIT $? >> work/max_r1/astra_body.log
