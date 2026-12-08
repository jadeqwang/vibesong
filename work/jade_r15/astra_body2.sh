#!/bin/bash
# Fresh Astra session on Jade body + clothes. Run inside tmux.
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp
codex exec resume 01a2568e-b1ef-7eb2-b0b1-a4e677f68ce1 -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/jade_r15/astra_body2_prompt.txt)" 2>&1 | tee -a work/jade_r15/astra_body.log
echo ASTRA_JADE2_EXIT $? >> work/jade_r15/astra_body.log
