#!/bin/bash
# r20 = collab xm10 recipe (tmp/collab_ear/recipe.sh xm07 chain + backfix + tonguefade) under r20 tags. Scripts copied to r20/ear (tag assert widened only).
set -e; cd /home/jade/Documents/vibesong/work/max_r1; P=.venv/bin/python; C=r20/ear
$P $C/captail.py aw4w r20c r0=.075 r1=.095 ring=2 a2=.4 z0=-.005 z1=.010
$P $C/rootfix.py r20c r20r
$P $C/cardtail.py r20r r20t
$P $C/backfix.py r20t r20b
$P $C/tonguefade.py r20b r20x1 k=1
