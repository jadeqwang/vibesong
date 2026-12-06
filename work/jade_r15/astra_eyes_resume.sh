#!/bin/bash
# Resume Astra on Jade's eyes after the Codex usage reset (Jade approved full access 2026-12-05 18:13).
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp
codex exec resume 01a248b1-ca76-71f2-b426-f606e120cc5e -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "You hit the usage limit at about 18:20; it has reset. Re-read the newest lines of engine/checkpoints/jade_char_r15.md (r26 FINAL is r26bA; check nothing newer shipped), then continue from your orbit diagnosis (doubled iris at yaw 60 from profile and 3/4 lash cards both active, muted lashes at yaw 10) per your brief work/jade_r15/astra_eyes_prompt.txt, finishing with ASTRA_EYES_REPORT.md and touch work/jade_r15/astra_eyes.done. Write your handoff line early and often: usage windows are short." 2>&1 | tee -a work/jade_r15/astra_eyes.log
echo ASTRA_JADE_EYES_EXIT2 $? >> work/jade_r15/astra_eyes.log
