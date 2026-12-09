cd /home/jade/Documents/vibesong
mkdir -p work/max_r1/tmp/astra_max7/tmp
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp/astra_max7/tmp
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/max_r1/astra_max7_prompt.txt)" 2>&1 | tee -a work/max_r1/astra_max7.log
echo ASTRA_MAX7_EXIT $? >> work/max_r1/astra_max7.log
