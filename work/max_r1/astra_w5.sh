#!/bin/bash
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp
mkdir -p work/max_r1/tmp/astra_w4
codex exec resume 01a247a1-e185-7912-8b44-148b32b80ae1 -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/max_r1/astra_w5_prompt.txt)" 2>&1 | tee -a work/max_r1/astra_eyes.log
echo ASTRA_EYES_EXIT9 $? >> work/max_r1/astra_eyes.log
