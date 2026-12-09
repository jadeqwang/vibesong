cd /home/jade/Documents/vibesong
export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
export TMPDIR=/home/jade/Documents/vibesong/work/jade_bun/3d_opus_e/tmp
claude -p --model opus --permission-mode auto "$(cat work/jade_bun/opus_bun3d_e_prompt.txt)" > work/jade_bun/opus_bun3d_e.log 2>&1
echo OPUS_BUNE_EXIT $? >> work/jade_bun/opus_bun3d_e.log
