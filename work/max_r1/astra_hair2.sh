#!/bin/bash
# Fresh Astra session on Max's hair. Run inside tmux.
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp
codex exec resume 01a2566f-a823-7353-b2d1-9c2381fe688b -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/max_r1/astra_hair2_prompt.txt)" 2>&1 | tee -a work/max_r1/astra_hair.log
echo ASTRA_HAIR2_EXIT $? >> work/max_r1/astra_hair.log
