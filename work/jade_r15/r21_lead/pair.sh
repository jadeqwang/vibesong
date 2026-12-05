#!/bin/bash
# pair.sh CAND BASE : r21 lead final pair (same minute): BASE = b1 recipe, CAND = prep21 + build21; then expressions for both
cd /home/jade/Documents/vibesong/work/jade_r15
C=$1; B=$2
if [ -n "$B" ]; then (./prep20.sh $B && HOLEGROW=0 SKINGROW=8 SKINCLEAN='do=hair,neck,lines' ./build20.sh $B eyes=1,0 closedcards) > log/build21_$B.log 2>&1; fi
(./prep21.sh $C && ./build21.sh $C eyes=1,0 closedcards) > log/build21_$C.log 2>&1
for t in $C $B; do E21_PIV=$PWD/build/${t}_eyepiv.npz merge20/expr.sh $t > log/expr21_$t.log 2>&1; done
echo PAIRDONE
