#!/bin/bash
# v48_acting: render_card.sh CARD NAME SLOT.mp4 -> engine/out/review/v48/acting/<CARD>_<NAME>.mp4 (540p, audio, same window as the v4.7 review clip).
# Swaps the LIVE clip for SLOT, renders, then RESTORES it from media/cutscenes/_work/v48/live_<file>.bak (trap, cmp-verified).
# IF INTERRUPTED restore all: for f in paper_0048/paper_0048_v47.mp4 paper_0223/paper_0223_v47.mp4 paper_0147/paper_0147_v47_b2fix_shift+0.mp4 jade_sing_bridge_1/fallback_card_v47_shift+3.mp4; do cp media/cutscenes/_work/v48/live_$(basename $f).bak media/cutscenes/$f; done
set -u; R=/home/jade/Documents/vibesong; M=$R/media/cutscenes; W=$R/media/cutscenes/_work/v48
case $1 in
  04) LIVE=paper_0048/paper_0048_v47.mp4; A=45; B=53;;
  05) LIVE=paper_0147/paper_0147_v47_b2fix_shift+0.mp4; A=105.6; B=110.8;;
  br) LIVE=jade_sing_bridge_1/fallback_card_v47_shift+3.mp4; A=124; B=129.4;;
  06) LIVE=paper_0223/paper_0223_v47.mp4; A=141.5; B=148;;
esac
BAK=$W/live_$(basename $LIVE).bak
trap "cp $BAK $M/$LIVE; cmp $BAK $M/$LIVE && echo restored $LIVE" EXIT
while pgrep -f "node render.js" > /dev/null; do sleep 15; done
cp $3 $M/$LIVE
cd $R/engine; export TMPDIR=$PWD/out/dev/tmp; O=out/review/v48/acting; mkdir -p $O
node render.js --show main --from $A --to $B --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --mp4 $O/$1_$2.mp4 --audio --workers 1 > $O/$1_$2.log 2>&1
echo "$1 $2 exit $? pageerr $(grep -ci 'pageerror' $O/$1_$2.log)"
