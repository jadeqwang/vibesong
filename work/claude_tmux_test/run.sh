cd /home/jade/Documents/vibesong
claude -p --model opus --permission-mode auto "Read-only test. Read docs/astra_queue.md and reply in 3 short lines: how many items it lists, the newest item's title, and the name of the model you are running as. Do not edit any files." > work/claude_tmux_test/out.txt 2>&1
echo CLAUDE_TMUX_EXIT $? >> work/claude_tmux_test/out.txt
