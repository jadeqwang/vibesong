#!/bin/bash
# r5/er/r4base2.sh TAG [extra viewpaint args] : = r5/er/r4base.sh + ER_ROUND=1 (GEO er_earround before er_earfit). EAR5 gate as r4base.sh.
cd /home/jade/Documents/vibesong/work/max_r1; source ./r4env.sh
if [ -n "$EAR5" ]; then [ -n "$ER_ROUND" ] && export XGEO3="$XGEO3 er_earround"; [ -z "$ER_NOFIT" ] && export XGEO3="$XGEO3 er_earfit"; fi
./r5/er/r3base.sh $1 "xmax=0.075 $2"
