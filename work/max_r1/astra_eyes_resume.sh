#!/bin/bash
# Resume Astra on Max's eyes after the Codex usage reset (Jade approved full access, 2026-12-05).
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp
codex exec resume 01a247a1-e185-7912-8b44-148b32b80ae1 -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "You hit the usage limit after starting Max's eyes; it has reset. Re-read the newest lines of engine/checkpoints/max_char_r1.md first (an Opus hair agent may have delivered a new Max hair snapshot in work/max_r1/hair2: keep the hair as it is in the build you start from; don't merge hair). Then continue Max's eyes per your original brief work/max_r1/astra_eyes_prompt.txt, finishing with ASTRA_EYES_REPORT.md and touch work/max_r1/astra_eyes.done." 2>&1 | tee -a work/max_r1/astra_eyes.log
echo ASTRA_EYES_EXIT2 $? >> work/max_r1/astra_eyes.log
