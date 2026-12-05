#!/bin/bash
# hm8.sh TAG [k=v ...] : r12 FINAL recipe (hm8) = r12.sh (hm7n recipe on face build u5A) + the temple switches. CPU only. -> out/TAG_hair.blend, out/TAG.glb
cd /home/jade/Documents/vibesong/work/jade_r15/hair3
./r12.sh $1 nedge=0 shelo=1.0 sbang=1 kret=-0.003 kretR=-0.0045 kr_a=12 kr_r=6 kr_b=31 kr_f=7 k12sm=4 edge_rows=60 sheet_rows=72 sf_y0=-0.050 sf_ty=-0.028 \
  sb12_off=0.0035 sb12_i0=8.5 sb12_n=4 sb12_w=0.0038 sb12_flag=2000.0 sb12_soft=0.5 sb12_fsoft=0.5 sb12_fw=1.4 "${@:2}"
