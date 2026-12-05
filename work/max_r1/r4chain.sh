#!/bin/bash
# r4 chain: n1 = n0 recipe + jawfit (geometry); n2 = n1 + JAWUV island + jawpaint
cd /home/jade/Documents/vibesong/work/max_r1
while pgrep -f "r3base.sh n0" >/dev/null; do sleep 5; done
XGEO3=jawfit ./r3base.sh n1 xmax=0.075 > log/n1.log 2>&1
XGEO3=jawfit JAWUV=1 ./r3base.sh n2 xmax=0.075 > log/n2.log 2>&1
