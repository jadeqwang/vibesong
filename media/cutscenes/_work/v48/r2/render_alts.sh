#!/bin/bash
cd /home/jade/Documents/vibesong
while pgrep -f render_timing.sh > /dev/null; do sleep 15; done
for t in 1 2 3; do media/cutscenes/_work/v48/render_card.sh 05 05h_t$t media/cutscenes/paper_0147/paper_0147_v48_05h_t${t}_lz_shift+0.mp4; done
for d in A B; do for t in 1 2 3; do media/cutscenes/_work/v48/render_card.sh 06 06${d}_t$t media/cutscenes/paper_0223/paper_0223_v48_06${d}_t${t}_lz_shift+0.mp4; done; done
echo ALL DONE
