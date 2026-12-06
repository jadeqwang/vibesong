#!/bin/bash
# Astra on Jade's eyes (Jade asked, 2026-12-05 18:08).
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/jade_r15/astra_eyes_prompt.txt)" 2>&1 | tee -a work/jade_r15/astra_eyes.log
echo ASTRA_JADE_EYES_EXIT $? >> work/jade_r15/astra_eyes.log
