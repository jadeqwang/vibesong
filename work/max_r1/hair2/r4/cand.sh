#!/bin/bash
# r4/cand.sh TAG HAIR.blend [key] : M4 clone (hair swapped) -> face cells (metric/out/TAG/scores.json) + judge zooms (out/TAG_z/) through r4/godot4
cd /home/jade/Documents/vibesong/work/max_r1/hair2; T=$1; HB=$2; Z=out/z_plain.json
if [ "$3" = "key" ]; then export KEYSHAPES='{"head_profile_l":{"crown_up":1.0},"head_profile_r":{"crown_up":1.0}}'; Z=out/z_key.json; else unset KEYSHAPES; fi
./r4/hswap.sh $T $HB $PWD/look.json
nice -n 10 ./r4/godot4/render.sh ../build/$T.glb $Z out/${T}_z ../build/${T}_look.json | grep -iE "error|fail" | head -5
echo "CAND $T done"
