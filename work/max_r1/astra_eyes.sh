#!/bin/bash
# Start Astra on Max's eyes (Jade approved full access, 2026-12-05) once: the Opus chin/jaw pass has handed off,
# any Opus interim on Max has handed off (max_opus.done), and the Codex usage limit has reset (after 14:20).
cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp
until [ -f work/max_r1/chinjaw.done ] && [ -f work/max_r1/max_opus.done ] && [ $(date +%s) -ge $(date -d '2026-12-05 14:20' +%s) ]; do sleep 60; done
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/max_r1/astra_eyes_prompt.txt)" 2>&1 | tee -a work/max_r1/astra_eyes.log
echo ASTRA_EYES_EXIT $? >> work/max_r1/astra_eyes.log
