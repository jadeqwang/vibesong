cd /home/jade/Documents/vibesong
export TMPDIR=/home/jade/Documents/vibesong/work/jade_bun/3d_astra/tmp
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/jade_bun/astra_bun3d_b_prompt.txt)" 2>&1 | tee -a work/jade_bun/astra_bun3d_b.log
echo ASTRA_BUNB_EXIT $? >> work/jade_bun/astra_bun3d_b.log
