#!/bin/bash
# Fresh Astra session on Charlie body+clothes. Run inside tmux.
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/charlie_r1/tmp
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/charlie_r1/astra_body_prompt.txt)" 2>&1 | tee -a work/charlie_r1/astra_body.log
echo ASTRA_CHARLIE_EXIT $? >> work/charlie_r1/astra_body.log
