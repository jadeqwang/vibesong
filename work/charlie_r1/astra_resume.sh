#!/bin/bash
cd /home/jade/Documents/vibesong
mkdir -p /home/jade/Documents/vibesong/work/charlie_r1/tmp; export TMPDIR=/home/jade/Documents/vibesong/work/charlie_r1/tmp
# wait (max 30 min) for the interim Opus agent to hand back
for i in $(seq 30); do [ -f work/charlie_r1/opus_handoff.done ] && break; sleep 60; done
codex exec resume 01a244b3-e430-7fe3-90f8-c9e6c48c38fb -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "You hit the usage limit mid-round; it has reset. While you were paused (again, 04:15 to 09:00), an Opus 5.5 teammate continued Charlie r1 in work/charlie_r1 so the GPU time wasn't lost. Before doing anything, read the latest lines of engine/checkpoints/charlie_char_r1.md (the Opus lines and its handoff line) and work/charlie_r1/OPUS_HANDOFF.md: files may have changed since your last look; build on its best build rather than redoing it. Then continue Charlie r1 with the same brief and rules. Jade noticed Charlie's blink is missing: make sure a working blink is in (check OPUS_HANDOFF.md for its status). Finish with work/charlie_r1/REPORT.md (credit what the Opus interim did)." 2>&1 | tee -a work/charlie_r1/astra.log
echo ASTRA_EXIT3 $? >> work/charlie_r1/astra.log
