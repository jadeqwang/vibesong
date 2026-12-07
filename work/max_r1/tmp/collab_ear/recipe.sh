#!/bin/bash
# COLLAB Max ears candidate recipe (run from anywhere). Base aw4w (pin). Each step a GLB tail; build/xm0N.glb + side files.
set -e; cd /home/jade/Documents/vibesong/work/max_r1; P=.venv/bin/python; C=tmp/collab_ear
$P $C/captail.py aw4w xm03 r0=.075 r1=.095 ring=2 a2=.4 z0=-.025 z1=-.005   # scalp-cap edge alpha feather near ears (front/top)
$P $C/rootfix.py xm03 xm05                                                    # ear-top root texel clean (tick/blot, L pale strip)
$P $C/cardtail.py xm05 xm06                                                   # profile ear-card tongue back-edge alpha blur
