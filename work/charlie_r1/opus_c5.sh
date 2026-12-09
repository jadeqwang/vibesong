cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/charlie_r1/tmp/opus_c5/tmp
claude -p --model opus --permission-mode auto "$(cat work/charlie_r1/opus_c5_prompt.txt)" > work/charlie_r1/opus_c5.log 2>&1
echo OPUS_C5_EXIT $? >> work/charlie_r1/opus_c5.log
