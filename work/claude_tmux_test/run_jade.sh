cd /home/jade/Documents/vibesong
claude -p --model opus --permission-mode auto "$(cat work/claude_tmux_test/jade_prompt.txt; echo; cat work/claude_tmux_test/common.txt)" > work/claude_tmux_test/jade.log 2>&1
echo CLAUDE_JADE_EXIT $? >> work/claude_tmux_test/jade.log
