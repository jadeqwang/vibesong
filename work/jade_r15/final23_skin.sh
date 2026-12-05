#!/bin/bash
# final23_skin.sh TAG : r22 SKIN branch = final22 (m5) + S23_ steps (all env-gated, unset = m5): prep23_skin.sh + build23_skin.sh with ear paint (frozen gain), whole-mouth repaint, lid sculpt + membrane, SKINGROW=24, KEEPGROW=9; then expressions.
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; T=$1
export S22_EARGAIN=$PWD/build/ear22_gain_m1.npz E21_LID=1 E21_MIRZ=1 E21_TUCK=1 E21_FILL=1 COVSKIP=0.004 E22_MEMB=1 E22_MEMB_ARGS=d1=60 KEEPGROW=9 SKINGROW=24
(./prep23_skin.sh $T && ./build23_skin.sh $T eyes=1,0 closedcards) > log/build22_$T.log 2>&1
E21_PIV=$PWD/build/${T}_eyepiv.npz merge20/expr.sh $T > log/expr22_$T.log 2>&1
echo FINALDONE $T   # standalone tools that pose the eyes (region.py, eyediag, gazesweep) need E21_PIV=build/TAG_eyepiv.npz E21_TUCK=1 E21_FILL=1
