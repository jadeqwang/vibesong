#!/bin/bash
# COLLAB Max ears candidate recipe (run from anywhere). Base aw4w (pin). Each step a GLB tail; build/xm0N.glb + side files.
set -e; cd /home/jade/Documents/vibesong/work/max_r1; P=.venv/bin/python; C=tmp/collab_ear
$P $C/captail.py aw4w xm03 r0=.075 r1=.095 ring=2 a2=.4 z0=-.025 z1=-.005   # scalp-cap edge alpha feather near ears (front/top)
$P $C/rootfix.py xm03 xm05                                                    # ear-top root texel clean (tick/blot, L pale strip)
$P $C/cardtail.py xm05 xm06                                                   # profile ear-card tongue back-edge alpha blur
# round 2: xm07 = front-only cap gate (fixes the L130 back-view block)
$P $C/captail.py aw4w xm07c r0=.075 r1=.095 ring=2 a2=.4 z0=-.005 z1=.010 && $P $C/rootfix.py xm07c xm07r && $P $C/cardtail.py xm07r xm07
# round 2: xm09 = xm07 + back-of-ear paint clean (A5)
$P $C/backfix.py xm07 xm09
# round 3: xm10 = xm09 + card skin-tongue fade (A4)
$P $C/tonguefade.py xm09 xm10 k=1
