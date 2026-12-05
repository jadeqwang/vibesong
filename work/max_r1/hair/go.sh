#!/bin/bash
# go.sh TAG [k=v ...] : gen.py -> out/TAG_hair.blend -> swap into build/m1.blend (memory only) -> out/TAG.glb -> Godot 9 views + 4x zooms -> out/TAG_r/ -> sheets + IoU
# GEN=0 skips generation and renders HB (default: the deliverable hair.blend; HB=none renders the bald baseline). Final: GEN=0 ./go.sh final render.sh takes the GPU lock itself.
cd /home/jade/Documents/vibesong/work/max_r1/hair; T=$1; shift; B=~/opt/blender-4.5.17-linux-x64/blender; F='handlers\|faceit\|arp_\|uvpack'
if [ "$GEN" != "0" ]; then nice -n 10 $B -b ../build/m1.blend -P gen.py -- $T "$@" > out/${T}_gen.log 2>&1; grep "^GEN" out/${T}_gen.log || { tail -6 out/${T}_gen.log; exit 1; }; fi
if [ "$GEN" = "0" ]; then HB=${HB:-$PWD/hair.blend}; else HB=${HB:-$PWD/out/${T}_hair.blend}; fi
nice -n 10 $B -b ../build/m1.blend -P swap.py -- $HB $PWD/out/$T.glb 2>&1 | grep -E "^SWAPPED"
nice -n 10 ../godot/render.sh out/$T.glb shots.json out/${T}_r ../godot/look_d.json | grep -iE "error|fail|hair surface" | head -8
../.venv/bin/python sheet.py out/${T}_r out/$T 2>&1 | grep -v Warn
