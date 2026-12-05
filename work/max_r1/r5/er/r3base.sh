#!/bin/bash
# r3base.sh TAG [extra viewpaint args] : round-3 recipe = r2base (m47: hair2, viewpaint face/protect) + closed-eye cards + unfold (eye folds) + $XGEO3
export CLOSEDCARDS=1 HAIRBLEND=${HAIRBLEND:-/home/jade/Documents/vibesong/work/max_r1/hair2/hair.blend} HAIRLOOK=${HAIRLOOK:-/home/jade/Documents/vibesong/work/max_r1/hair2/look.json} UNFOLDR=${UNFOLDR:-0.035} XGEO="unfold $XGEO3"
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/tmp FEAT=${FEAT-1} DEDITHER=${DEDITHER-dsig=1.5}
cd /home/jade/Documents/vibesong/work/max_r1; ./r5/er/r2base.sh $1 "views=head_front,head_q34_l,head_q34_r,head_profile_l,head_profile_r face=1 noneck=1 noears=1 lo3=0.30 hi3=0.55 protect=1 $2"
