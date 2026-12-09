cd /home/jade/Documents/vibesong
mkdir -p work/jade_bun/3d_astra_h/tmp
export TMPDIR=/home/jade/Documents/vibesong/work/jade_bun/3d_astra_h/tmp
codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat work/jade_bun/astra_bun3d_h_prompt.txt)" 2>&1 | tee -a work/jade_bun/astra_bun3d_h.log
echo ASTRA_BUNH_EXIT $? >> work/jade_bun/astra_bun3d_h.log
