#!/bin/bash
# v48_acting03: swap paper_0020_v47.mp4 to each variant, render 540p 17-26 with audio to engine/out/review/v48/acting03/NAME.mp4, then RESTORE the live clip (trap).
# IF INTERRUPTED: cp media/cutscenes/_work/v48/c03/paper_0020_v47.live.bak media/cutscenes/paper_0020/paper_0020_v47.mp4
set -u; M=/home/jade/Documents/vibesong/media/cutscenes/paper_0020; BAK=/home/jade/Documents/vibesong/media/cutscenes/_work/v48/c03/paper_0020_v47.live.bak
trap "cp $BAK $M/paper_0020_v47.mp4; cmp $BAK $M/paper_0020_v47.mp4 && echo restored live clip" EXIT
cd /home/jade/Documents/vibesong/engine; export TMPDIR=$PWD/out/dev/tmp; O=out/review/v48/acting03
for k in "$@"; do cp $M/paper_0020_v48_${k}_lz_shift+0.mp4 $M/paper_0020_v47.mp4
  node render.js --show main --from 17 --to 26 --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --mp4 $O/p03_v48_$k.mp4 --audio --workers 1 > $O/p03_v48_$k.log 2>&1
  echo "$k exit $? pageerr $(grep -ci 'pageerror' $O/p03_v48_$k.log) clip $(grep -o '\[paper\] paper.p03 [^ ]*' $O/p03_v48_$k.log | head -1)"; done
