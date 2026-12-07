#!/bin/bash
cd /home/jade/Documents/vibesong
mkdir -p work/charlie_r1/tmp/astra_fringe3; export TMPDIR=/home/jade/Documents/vibesong/work/charlie_r1/tmp
codex exec resume 01a244b3-e430-7fe3-90f8-c9e6c48c38fb -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/charlie_r1/astra_w_fringe3_prompt.txt)" 2>&1 | tee -a work/charlie_r1/astra.log
echo ASTRA_FRINGE3_EXIT $? >> work/charlie_r1/astra.log
