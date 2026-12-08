cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/charlie_r1/tmp
codex exec resume 01a25708-f96f-7eb0-9128-0d3a29e59f0c -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/charlie_r1/astra_body2_prompt.txt)" 2>&1 | tee -a work/charlie_r1/astra_body.log
echo ASTRA_CHARLIE2_EXIT $? >> work/charlie_r1/astra_body.log
