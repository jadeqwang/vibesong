#!/bin/bash
# jr10.sh TAG [TAG..] : r10 judge renders, same batch, on q8: TAG 'l0' (= i20 defaults) with the SHIPPED shader + look (../godot, out/look8_q8.json), every other TAG with the r10 shader (godot10) + ${LOOK10:-out/look10_e1.json}. shots8.json (34 shots) -> out/TAG_r + zoom crops (sheet.py). go.sh/render.sh lock the GPU themselves.
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; export BASE8=q8; . ./env8.sh
for T in "$@"; do
  if [ $T = l0 ]; then GEN=0 SHOTS=shots8.json ./go.sh $T; else GEN=0 GD=$PWD/godot10 LOOK=${LOOK10:-out/look10_e1.json} SHOTS=shots8.json ./go.sh $T; fi
done 2>&1 | grep -v "^$"
