#!/bin/bash
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp
mkdir -p work/jade_r15/tmp/astra_handover2
codex exec resume 01a248b1-ca76-71f2-b426-f606e120cc5e -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/jade_r15/astra_w_handover2_prompt.txt)" 2>&1 | tee -a work/jade_r15/astra_eyes.log
echo ASTRA_HANDOVER2_EXIT $? >> work/jade_r15/astra_eyes.log
