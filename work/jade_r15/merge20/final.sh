#!/bin/bash
# final.sh CAND BASE : r20 merge final pair on hair h12: BASE = j7 recipe (prep19 + build19), CAND = prep20 + build20 (hair shadow cleaned), CANDs = same with do=neck,lines; expressions for all
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; C=$1; B=$2
export HAIRLOOK=$PWD/build/hair3_look_snap_h12.json HAIRBLEND=$PWD/build/hair3_snap_h12.blend
(./prep19.sh $B && ./build19.sh $B eyes=1,0 closedcards) > log/build20_$B.log 2>&1
(./prep20.sh $C && HOLEGROW=0 SKINGROW=8 SKINCLEAN="do=hair,neck,lines" ./build20.sh $C eyes=1,0 closedcards) > log/build20_$C.log 2>&1
tmp/merge/iter.sh ${C}s $C "do=neck,lines" > log/build20_${C}s.log 2>&1
for t in $B $C ${C}s; do KEEPXGAZE=$([ $t = $B ] && echo 1) tmp/merge/expr.sh $t > log/expr_$t.log 2>&1; done
echo FINALDONE
