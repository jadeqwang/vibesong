#!/bin/bash
# v48_acting03 timing: swap paper_0020_v48.mp4 to A1 shift+K, render 540p 17-26 with audio -> engine/out/review/v48/acting03/p03_A1_shift+K.mp4, then RESTORE +0 (trap, cmp).
# IF INTERRUPTED: cp media/cutscenes/paper_0020/paper_0020_v48_A1_shift+0.mp4 media/cutscenes/paper_0020/paper_0020_v48.mp4
set -u; M=/home/jade/Documents/vibesong/media/cutscenes/paper_0020; LIVE=$M/paper_0020_v48_A1_shift+0.mp4
trap "cp $LIVE $M/paper_0020_v48.mp4; cmp $LIVE $M/paper_0020_v48.mp4 && echo restored +0" EXIT
cd /home/jade/Documents/vibesong/engine; export TMPDIR=$PWD/out/dev/tmp; O=out/review/v48/acting03
for K in "$@"; do cp "$M/paper_0020_v48_A1_shift+$K.mp4" $M/paper_0020_v48.mp4
  node render.js --show main --from 17 --to 26 --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --mp4 "$O/p03_A1_shift+$K.mp4" --audio --workers 1 > "$O/p03_A1_shift+$K.log" 2>&1
  echo "+$K exit $? pageerr $(grep -ci 'pageerror' "$O/p03_A1_shift+$K.log")"; done
