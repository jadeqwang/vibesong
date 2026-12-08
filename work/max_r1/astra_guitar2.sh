cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp
codex exec resume 01a25705-0a4f-7022-b63a-a8847c11fd60 -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/max_r1/astra_guitar2_prompt.txt)" 2>&1 | tee -a work/max_r1/astra_guitar.log
echo ASTRA_GUITAR2_EXIT $? >> work/max_r1/astra_guitar.log
