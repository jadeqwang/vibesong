#!/bin/bash
# hm.sh TAG [k=v ...] : r11 build = mk10.sh with the r11 base recipe (l10 args + r11 switches); later k=v override earlier ones. CPU only.
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; T=$1; shift
./mk10.sh $T sf_umax=0.8 uvc=1 cap_eb=0.014 round=0.15 pn=1 tips=1 c9=1 ul=4 nstray=6 nfly=6 nr=44 tip_rows=28 ul_y=-0.008 ride_clr=0.012 "$@"
