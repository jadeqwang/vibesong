#!/bin/bash
# v2 | v3 pairs: frame of half1_pl_v2.mp4 next to a fresh --art2d pl still (1280x720 each)
cd /home/jade/Documents/vibesong/engine; export TMPDIR=$PWD/out/dev/tmp; O=out/dev/half1_v3/core/pairs; mkdir -p $O/_v3 $O/_v2
TS="$@"; l=""; for t in $TS; do l="$l,$t:$O/_v3/v3_$t.png"; done
node render.js --show main --stills ${l#,} --res 1280x720 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl 2>&1 | grep -i "error\|wrote"
for t in $TS; do ffmpeg -v error -y -ss $t -i out/review/half1_pl_v2.mp4 -frames:v 1 $O/_v2/v2_$t.png
  ffmpeg -v error -y -i $O/_v2/v2_$t.png -i $O/_v3/v3_$t.png -filter_complex "[0]drawtext=text='v2  $t s':x=12:y=12:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6[a];[1]drawtext=text='v3  $t s':x=12:y=12:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6[b];[a][b]hstack" $O/pair_$t.png; done
