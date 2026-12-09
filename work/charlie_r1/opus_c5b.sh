cd /home/jade/Documents/vibesong
export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
export TMPDIR=/home/jade/Documents/vibesong/work/charlie_r1/tmp/opus_c5/tmp
claude -p --model opus --permission-mode auto "$(cat work/charlie_r1/opus_c5b_prompt.txt)" > work/charlie_r1/opus_c5b.log 2>&1
echo OPUS_C5B_EXIT $? >> work/charlie_r1/opus_c5b.log
