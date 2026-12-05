#!/bin/bash
# hm10.sh TAG [k=v ...] : r14 FINAL recipe (hm10) = hm9 recipe through gen_r14.py (= gen_hm10.py: gen_hm9.py + r14 switches, all default off) + loose outer locks (nloose, lo_*; tag 18) with 3 ear locks per side,
# per-lock waves in the lengths (wav3), solid sideburn locks rooted under the hem (sb14*), wider sideburn top (sf_y0), 4 mm wider at ear height (xw14), crown apex shift taken back (crn_f / crn_b), under-lobe sheet out of the
# value groups (ul_ns), thinner darker flyaways, bolder temple lock (sb12_*), shorter part (part_f*). H14BASE=1 gives plain hm9. TAG must start with h14x. CPU only. -> out/TAG_hair.blend, out/TAG.glb (swapped into build/r25dA.blend in memory)
cd /home/jade/Documents/vibesong/work/jade_r15/hair3
R14="wav3=0.002 nloose=9 lo_wt=0.006 lo_bold=0.3 lo_w=0.75 lo_tp=0.7 lo_h=0.55 lo_z0=1.45 lo_z1=1.34 xw14=0.006 xw14_z=1.455 xw14_s=0.035 crn_f=0.3 crn_b=0.5 ul_ns=1 fly_w=0.6 fly_a=2.0 tip_rows=34 part_f0=0.3 part_f1=0.55"
[ "$H14BASE" = "1" ] && R14=""
./h14g.sh $1 uv2=1 npeel=14 peel_h=1.2 peel_z0=1.42 peel_zl=1.26 peel_f0=0.7 peel_wv=0.15 peel_tp=0.75 sf_up=0.3 sb12_i0=10.0 sb12_w=0.0032 sb12_n=3 $R14 "${@:2}"
