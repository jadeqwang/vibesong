#!/bin/bash
# hm9.sh TAG : r13 FINAL recipe (hm9 = judged candidate h13B/h13g) = hm8 recipe (via h13g.sh / gen_h13.py = gen_hm9.py) + rest-position UV2 (uv2=1), side-bang lock on its own uv flag 2250 starting lower and thinner
# (sb12_i0 10, w 3.2 mm, 3 companions), sideburn strands start at the hem (sf_up .3), 14 peel locks per side below the ear top. TAG must start with h13. CPU only. -> out/TAG_hair.blend, out/TAG.glb (swapped into build/r25dA.blend in memory)
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; ./h13g.sh $1 uv2=1 npeel=14 peel_h=1.2 peel_z0=1.42 peel_zl=1.26 peel_f0=0.7 peel_wv=0.15 peel_tp=0.75 sf_up=0.3 sb12_i0=10.0 sb12_w=0.0032 sb12_n=3 "${@:2}"
