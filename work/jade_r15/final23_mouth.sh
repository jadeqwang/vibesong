#!/bin/bash
# final22.sh TAG : r21 FINAL recipe (= m5): prep23_mouth.sh + build23_mouth.sh with ear paint (frozen gain), whole-mouth repaint, lid sculpt + membrane, SKINGROW=24, KEEPGROW=9; then expressions.
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; T=$1
export S22_EARGAIN=$PWD/build/ear22_gain_m1.npz E21_LID=1 E21_MIRZ=1 E21_TUCK=1 E21_FILL=1 COVSKIP=0.004 E22_MEMB=1 E22_MEMB_ARGS=d1=60 KEEPGROW=9 SKINGROW=24
# r22 open mouths (M23_OFF=1 = m5 recipe exactly): rim roll + side widening (liprim21), rim subdivision (lipsub23), corner texel clean (rimclean23), CC0 library teeth/gums/tongue (mouth23_lib); the m5 sock ramp stays (a fully dark sock, OM20LOOK="r0=-0.45 rspan=0.3", shows as a dark speck at the neutral 3/4 mouth corners)
if [ -z "$M23_OFF" ]; then
export M23_ROLL=1 M23_WIDE=0.6 M23_LIPSUB=1 M23_RIMCLEAN=1 M21_RIMARGS="cornit=8"
export M23_LIB=$PWD/dl/blender_hbm/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend M23_LIB_ARGS="gdepth=0.022 libtilt=0.26 libtw=1.25 libdome=0.004 show=0.0065"
export M23_LOOK="{'MH_Teeth': {'gum_amount': 1.0, 'col': [0.85, 0.76, 0.73], 'gum_col': [0.30, 0.10, 0.08]}, 'MH_Tongue': {'col': [0.84, 0.42, 0.40], 'depth_amount': 0.95, 'sheen': 0.05, 'form': 0.4}}"
fi
(./prep23_mouth.sh $T && ./build23_mouth.sh $T eyes=1,0 closedcards) > log/build23_$T.log 2>&1
E21_PIV=$PWD/build/${T}_eyepiv.npz merge20/expr.sh $T > log/expr23_$T.log 2>&1
echo FINALDONE $T   # standalone tools that pose the eyes (region.py, eyediag, gazesweep) need E21_PIV=build/TAG_eyepiv.npz E21_TUCK=1 E21_FILL=1
