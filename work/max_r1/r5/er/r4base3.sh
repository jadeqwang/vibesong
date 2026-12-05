#!/bin/bash
# r5/er/r4base3.sh TAG [extra viewpaint args] : er recipe = n9 (r4base.sh) + EAR5 switches. With EAR5 unset = n9.
#   EAR5=1 -> texture steps in r5/er/mbuild.sh: er_ghostwipe (ER_NOGHOST skips), er_earpaint (ER_NOPAINT skips), er_eargain apply if file $ER_EARGAIN exists
#   GEO (after jawfit): ER_UJ=1 unfoldjaw ; ER_ROUND=1 er_earround ; er_earfit unless ER_NOFIT=1
cd /home/jade/Documents/vibesong/work/max_r1; source ./r4env.sh
if [ -n "$EAR5" ]; then [ -n "$ER_UJ" ] && export XGEO3="$XGEO3 unfoldjaw"; [ -n "$ER_ROUND" ] && export XGEO3="$XGEO3 er_earround"; [ -z "$ER_NOFIT" ] && export XGEO3="$XGEO3 er_earfit"; fi
./r5/er/r3base.sh $1 "xmax=0.075 $2"
