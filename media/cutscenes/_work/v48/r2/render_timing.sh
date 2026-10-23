#!/bin/bash
cd /home/jade/Documents/vibesong
for K in 0 2 4 6; do media/cutscenes/_work/v48/render_card.sh 04 t2_shift+$K media/cutscenes/paper_0048/paper_0048_v48_t2_shift+$K.mp4; done
for K in 0 2 4 6; do media/cutscenes/_work/v48/render_card.sh br t2_shift+$K media/cutscenes/jade_sing_bridge_1/fallback_card_v48_t2_shift+$K.mp4; done
echo ALL DONE
