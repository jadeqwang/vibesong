#!/bin/bash
# rend_turn.sh TAG : four turnaround views (+id) and three 1024 head close-ups -> r_TAG, r_TAGid
set -eu
cd "$(dirname "$0")"; source env.sh
t=$1
export XDG_DATA_HOME="$PWD/tmp/data"
/home/jade/Documents/vibesong/tools/collab/gpu_yield.sh godot/render.sh "build/$t.glb" build/turn_shots.json "r_$t" "$PWD/ac_look.json" > "tmp/rend_$t.log" 2>&1
mkdir -p "r_${t}id"
for i in 0 1 2 3; do test -s "r_$t/id_xcc_body_p$i.png"; ln -sf "../r_$t/id_xcc_body_p$i.png" "r_${t}id/xcc_body_p$i.png"; done
