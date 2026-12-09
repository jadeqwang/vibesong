cd /home/jade/Documents/vibesong
export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp/fable_max6/tmp
claude -p --model claude-fable-5-2 --permission-mode auto "$(cat work/max_r1/fable_max6_prompt.txt)" > work/max_r1/fable_max6.log 2>&1
echo FABLE_MAX6_EXIT $? >> work/max_r1/fable_max6.log
