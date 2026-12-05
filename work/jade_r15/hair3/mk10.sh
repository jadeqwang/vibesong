#!/bin/bash
# mk10.sh TAG [k=v ...] : r10 = g9.sh (gen + CPU probe) + swap into build/q8.blend in memory -> out/TAG.glb (CPU only, no GPU). GEN=0 reuses out/TAG_hair.blend
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; export BASE8=${BASE8:-q8}; . ./env8.sh; T=$1; shift
[ "$GEN" != "0" ] && ./g9.sh $T "$@" | tail -2
nice ~/opt/blender-4.5.17-linux-x64/blender -b ../build/$BASE.blend -P swap8.py -- ${HB:-$PWD/out/${T}_hair.blend} $PWD/out/$T.glb 2>&1 | grep -E "^SWAPPED"
