cd /home/jade/Documents/vibesong
export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
export TMPDIR=/home/jade/Documents/vibesong/work/jade_bun/3d_opus/tmp
mkdir -p $TMPDIR
claude -p --model opus --permission-mode auto "$(cat work/jade_bun/opus_bun3d_c_prompt.txt)" > work/jade_bun/opus_bun3d_c.log 2>&1
echo OPUS_BUNC_EXIT $? >> work/jade_bun/opus_bun3d_c.log
