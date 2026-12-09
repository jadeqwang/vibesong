cd /home/jade/Documents/vibesong
mkdir -p work/jade_r15/tmp/astra_j7/tmp
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_j7/tmp
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/jade_r15/astra_j7_prompt.txt)" 2>&1 | tee -a work/jade_r15/astra_j7.log
echo ASTRA_J7_EXIT $? >> work/jade_r15/astra_j7.log
