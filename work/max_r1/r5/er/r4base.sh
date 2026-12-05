#!/bin/bash
# r5/er/r4base.sh TAG [extra viewpaint args] : = r4base.sh (lead n9 recipe) through the er copies; EAR5=1 turns on the ear steps (else bit-identical to n9).
#   EAR5 steps: GEO er_earfit after jawfit (ER_NOFIT=1 skips) ; mbuild: er_earpaint after texfill (ER_NOPAINT=1 skips), er_eargain apply if ER_EARGAIN file exists.
cd /home/jade/Documents/vibesong/work/max_r1; source ./r4env.sh; [ -n "$EAR5" ] && [ -z "$ER_NOFIT" ] && export XGEO3="$XGEO3 er_earfit"
./r5/er/r3base.sh $1 "xmax=0.075 $2"
