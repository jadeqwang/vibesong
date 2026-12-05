#!/bin/bash
# h14g.sh TAG [k=v ...] : r13 hair recipe = hm8 recipe run through gen_r14.py (copy of gen_r25.py + r13 switches, default off), generated against face base u5A (as hm8), swapped into build/r25dA.blend in memory.
# CPU only. -> out/TAG_hair.blend, out/TAG.glb. GEN=0 reuses the blend. TAG must start with h13.
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; export BASE8=u5A; . ./env8.sh; T=$1; shift
case $T in h14x*) ;; *) echo "tag must start with h14x"; exit 1;; esac
[ "$GEN" != "0" ] && nice ~/opt/blender-4.5.17-linux-x64/blender -b -P gen_r14.py -- $T sf_umax=0.8 uvc=1 cap_eb=0.014 round=0.15 pn=1 tips=1 c9=1 ul=4 nstray=6 nfly=6 nr=44 tip_rows=28 ul_y=-0.008 ride_clr=0.012 \
  crown=1 long=0 nedge=5 cap_eb=0.026 ul_y=-0.014 nstray=0 nfly=5 fp9=1 f9_y=-0.006 f9_nf=0 \
  nedge=0 shelo=1.0 sbang=1 kret=-0.003 kretR=-0.0045 kr_a=12 kr_r=6 kr_b=31 kr_f=7 k12sm=4 edge_rows=60 sheet_rows=72 sf_y0=-0.050 sf_ty=-0.028 \
  sb12_off=0.0035 sb12_i0=8.5 sb12_n=4 sb12_w=0.0038 sb12_flag=2250.0 sb12_soft=0.5 sb12_fsoft=0.5 sb12_fw=1.4 $H14ARGS "$@" 2>&1 | grep -E "^GEN|^EARPUSH|^H14|^H13|Error:|^  File \"/home/jade/Doc"
nice ~/opt/blender-4.5.17-linux-x64/blender -b ../build/r25dA.blend -P swap8.py -- ${HB:-$PWD/out/${T}_hair.blend} $PWD/out/$T.glb 2>&1 | grep -E "^SWAPPED"
