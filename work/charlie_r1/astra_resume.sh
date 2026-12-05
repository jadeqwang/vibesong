#!/bin/bash
cd /home/jade/Documents/vibesong
codex exec resume 01a244b3-e430-7fe3-90f8-c9e6c48c38fb -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "You hit the usage limit mid-round; it has reset. Continue Charlie r1 from where you stopped (see engine/checkpoints/charlie_char_r1.md and your files in work/charlie_r1). Same brief and rules. Finish with work/charlie_r1/REPORT.md." 2>&1 | tee -a work/charlie_r1/astra.log
echo ASTRA_EXIT2 $? >> work/charlie_r1/astra.log
