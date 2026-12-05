#!/bin/bash
# final23_eyes.sh TAG : r22 EYES branch candidate = final22 + E23_WARP=1 E23_IRISCARD=q34 (override by env; E23_OFF=1 = final22).
# was: final22.sh TAG : r21 FINAL recipe (= m5): prep22.sh + build22.sh with ear paint (frozen gain), whole-mouth repaint, lid sculpt + membrane, SKINGROW=24, KEEPGROW=9; then expressions.
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; T=$1
export S22_EARGAIN=$PWD/build/ear22_gain_m1.npz E21_LID=1 E21_MIRZ=1 E21_TUCK=1 E21_FILL=1 COVSKIP=0.004 E22_MEMB=1 E22_MEMB_ARGS=d1=60 KEEPGROW=9 SKINGROW=24
[ -z "$E23_OFF" ] && export E23_WARP=${E23_WARP:-1} E23_IRISCARD=${E23_IRISCARD:-q34} E23_HOLEIN=${E23_HOLEIN:-2.5}
[ -n "$BUILDONLY" ] || ./prep23_eyes.sh $T > log/prep23_$T.log 2>&1
(./build23_eyes.sh $T eyes=1,0 closedcards) > log/build23_$T.log 2>&1
E21_PIV=$PWD/build/${T}_eyepiv.npz merge20/expr.sh $T > log/expr23_$T.log 2>&1
echo FINALDONE $T   # standalone tools that pose the eyes (region.py, eyediag, gazesweep) need E21_PIV=build/TAG_eyepiv.npz E21_TUCK=1 E21_FILL=1
