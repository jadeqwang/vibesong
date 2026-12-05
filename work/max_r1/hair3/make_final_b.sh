#!/bin/bash
# make_final_b.sh : hair3b = hair3 final + temple-band protection (protv=head_front protx=.9) -> hair_b.blend (out/finb_*). Alt (stronger temple band): protx=0.75 = b5 = hair_b_alt.blend
cd /home/jade/Documents/vibesong/work/max_r1/hair3
./go.sh finb $(cat params_b.txt) corr=$PWD/corr_c2.npz && cp out/finb_hair.blend hair_b.blend && echo "hair_b.blend updated"
