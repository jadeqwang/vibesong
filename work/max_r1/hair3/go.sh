#!/bin/bash
# go.sh TAG [k=v ...] : gen.py -> out/TAG_hair.blend -> swap into build/m38.blend (memory only) -> out/TAG.glb -> Godot 9 views + 4x zooms -> out/TAG_r/ -> sheets + IoU
# GEN=0 skips generation and renders HB (default: hair3/hair.blend; HB=none = bald; HB=../hair/hair.blend = round 1). LOOK=look json (default hair3/look.json). render.sh takes the GPU lock itself.
export TMPDIR=/home/jade/Documents/vibesong/work/max_r1/hair3/out/tmp; cd /home/jade/Documents/vibesong/work/max_r1/hair3; T=$1; shift; B=~/opt/blender-4.5.17-linux-x64/blender; BASE=${BASE:-m51}; LOOK=${LOOK:-$PWD/look.json}
if [ "$GEN" != "0" ]; then nice -n 10 $B -b ../build/$BASE.blend -P gen.py -- $T "$@" > out/${T}_gen.log 2>&1; grep "^GEN" out/${T}_gen.log || { tail -6 out/${T}_gen.log; exit 1; }; fi
if [ "$GEN" = "0" ]; then HB=${HB:-$PWD/hair.blend}; else HB=${HB:-$PWD/out/${T}_hair.blend}; fi
nice -n 10 $B -b ../build/$BASE.blend -P swap.py -- $HB $PWD/out/$T.glb 2>&1 | grep -E "^SWAPPED"
nice -n 10 ./godot/render.sh out/$T.glb ${SHOTS:-shots.json} out/${T}_r $LOOK | grep -iE "error|fail" | head -8
[ "$NOSHEET" = "1" ] || ../.venv/bin/python sheet.py out/${T}_r out/$T 2>&1 | grep -v Warn
