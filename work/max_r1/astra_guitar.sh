#!/bin/bash
# Fresh Astra session on Max guitar pose. Run inside tmux.
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/max_r1/astra_guitar_prompt.txt)" 2>&1 | tee -a work/max_r1/astra_guitar.log
echo ASTRA_GUITAR_EXIT $? >> work/max_r1/astra_guitar.log
