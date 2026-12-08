#!/bin/bash
# Fresh Astra session on Jade body + clothes. Run inside tmux.
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/jade_r15/astra_body_prompt.txt)" 2>&1 | tee -a work/jade_r15/astra_body.log
echo ASTRA_JADE_EXIT $? >> work/jade_r15/astra_body.log
