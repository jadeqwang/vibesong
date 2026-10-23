#!/bin/bash
cd /home/jade/Documents/vibesong
for t in 1 2 3; do media/cutscenes/_work/v48/render_card.sh 04 t$t media/cutscenes/paper_0048/paper_0048_v48_t${t}_lz_shift+0.mp4; done
for t in 1 2 3; do media/cutscenes/_work/v48/render_card.sh 05 t$t media/cutscenes/paper_0147/paper_0147_v48_t${t}_lz_shift+0.mp4; done
for t in 1 2 3; do media/cutscenes/_work/v48/render_card.sh br t$t media/cutscenes/jade_sing_bridge_1/fallback_card_v48_t${t}_lz_shift+0.mp4; done
for t in 1 2 3; do media/cutscenes/_work/v48/render_card.sh 06 t$t media/cutscenes/paper_0223/paper_0223_v48_t${t}_lz_shift+0.mp4; done
echo ALL DONE
