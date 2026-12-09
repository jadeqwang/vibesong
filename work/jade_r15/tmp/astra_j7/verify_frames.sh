#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/tools_env.sh"
bun=../../../jade_bun/3d_astra_f
head=../opus_j5/audit/head_shots.json
main=build/aj7_core_j1c.glb
updo=build/oj_core_j1c_bun3d_f_aj7.glb
idlook=../astra_j6/audit/id_look.json
mkdir -p tmp/bunviewer
cp -r "$bun/godot/." tmp/bunviewer/
cp ../astra_j6/godot/shaders/j6_id.gdshader tmp/bunviewer/shaders/
"$py" prepare.py
run() {
    local model=$1 shots=$2 dir=$3 look=${4:-../opus_j5/audit/aj_look.json}
    ./render.sh "$model" "$shots" "$dir" "$look" >"tmp/$(basename "$dir").log" 2>&1
}
run "$main" "$head" audit/proof/core
run "$main" "$head" audit/id_core "$idlook"
run "$main" audit/body.json audit/nohair_turn audit/nohair_look.json
run tmp/blank.glb audit/body.json audit/nohair_blank_turn audit/nohair_look.json
export VIEWER=tmp/bunviewer
run "$main" audit/body.json audit/hair_id audit/hair_id_look.json
run "$updo" "$head" audit/proof/bun
run "$updo" "$head" audit/id_bun "$idlook"
run tmp/bun_bare.glb "$head" audit/id_bun_bare
# Reuse the J6 bare hair-down frames. Bare pixels above the knees have
# identical underlying geometry in J6 and J7.
ln -sfn ../../astra_j6/audit/id_bare audit/id_core_bare
for variant in core bun; do
    if [[ "$variant" == core ]]; then export J7_SCORE_GLB=$main; else export J7_SCORE_GLB=$updo; fi
    mkdir -p audit/proof/"${variant}_masked"
    cp audit/proof/"$variant"/head_*.png audit/proof/"${variant}_masked"/
    ./score.sh "$variant"
    ./score.sh "${variant}_masked" "audit/id_$variant"
done
run "$updo" audit/body.json audit/bun_turn
run "$bun/build/oj_core_j1c_bun3d_f.glb" "$head" audit/id_bun_start "$idlook"
ln -sfn id_bun_bare audit/id_bun_start_bare
mkdir -p audit/proof/bun_start_masked
cp "$bun"/proof/f/head_*.png audit/proof/bun_start_masked/
J7_SCORE_GLB="$bun/build/oj_core_j1c_bun3d_f.glb" ./score.sh bun_start_masked audit/id_bun_start
"$py" bun_gates.py
J7_SCORE_GLB="$updo" ./score.sh bun_accessory_masked
