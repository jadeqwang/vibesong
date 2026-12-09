cd /home/jade/Documents/vibesong
export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp/opus_max10/tmp
claude -p --model opus --permission-mode auto "$(cat work/max_r1/opus_max10_prompt.txt)" > work/max_r1/opus_max10.log 2>&1
echo OPUS_MAX10_EXIT $? >> work/max_r1/opus_max10.log
