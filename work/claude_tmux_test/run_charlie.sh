cd /home/jade/Documents/vibesong
claude -p --model opus --permission-mode auto "$(cat work/claude_tmux_test/charlie_prompt.txt; echo; cat work/claude_tmux_test/common.txt)" > work/claude_tmux_test/charlie.log 2>&1
echo CLAUDE_CHARLIE_EXIT $? >> work/claude_tmux_test/charlie.log
