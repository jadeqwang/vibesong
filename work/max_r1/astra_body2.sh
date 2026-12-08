#!/bin/bash
# Round 2: resume the Astra Max-body session. Run inside tmux.
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp
codex exec resume 01a25409-12a5-72b2-8047-a407181a1a1b -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/max_r1/astra_body2_prompt.txt)" 2>&1 | tee -a work/max_r1/astra_body.log
echo ASTRA_BODY2_EXIT $? >> work/max_r1/astra_body.log
