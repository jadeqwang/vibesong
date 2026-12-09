cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/charlie_r1/tmp/astra_c9/tmp
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/charlie_r1/astra_c9_prompt.txt)" 2>&1 | tee -a work/charlie_r1/astra_c9.log
echo ASTRA_C9_EXIT $? >> work/charlie_r1/astra_c9.log
