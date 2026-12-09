#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source am_env.sh
a=../astra_guitar
base=$1;tag=$2
mkdir -p build phys audit
[[ -e ag_ao_blender.py ]] || ln -s ../astra_guitar/ag_ao_blender.py ag_ao_blender.py
export XMG_BUILD="$PWD/build/${tag}_base.glb" XMG_CHAIN_STEP=2 XMG_CELL_ROUND=.004 XMG_SEGM=.002 XMG_PIN=1
"$PY" am_cuffs.py "$base" "$XMG_BUILD"
"$PY" "$a/ag_recipe.py" export "$a/build/ag14.glb" "$a/build/ag14_pose.json" "audit/${tag}_source_recipe.json"
"$PY" "$a/ag_recipe.py" apply "$XMG_BUILD" "audit/${tag}_source_recipe.json" "audit/${tag}_replay.json"
"$PY" - "$tag" <<'PY'
import sys,json
tag=sys.argv[1]; p=json.load(open(f'audit/{tag}_replay.json'))['place'];p['C'][1]+=.019;p['elev']+=1.5
json.dump(p,open(f'audit/{tag}_place_guess.json','w'))
PY
"$PY" "$a/ag_setz.py" "$XMG_BUILD" "audit/${tag}_replay.json" "audit/${tag}_place_guess.json" "audit/${tag}_place.json" gap_mm=2.5
"$PY" am_guitar.py "$XMG_BUILD" "audit/${tag}_replay.json" "audit/${tag}_place.json" "audit/${tag}_moved.json"
"$PY" "$a/ag14_support.py" "$XMG_BUILD" "audit/${tag}_moved.json" "audit/${tag}_supported.json"
"$PY" "$a/xmg_finalize.py" "audit/${tag}_supported.json" "build/${tag}_pose.json" neck_p=5 neck_y=12 head_p=7 head_y=16
"$PY" "$a/xmg_physin.py" "build/${tag}_pose.json" "phys/in_$tag.json"
node "$a/phys/xmg_phys.mjs" "phys/in_$tag.json" "phys/${tag}_settle.json" .933 .70 1
"$PY" "$a/xmgf_chain.py" "phys/in_$tag.json" "phys/${tag}_settle.json" "build/${tag}_chain.npy"
"$PY" am_route.py "$XMG_BUILD" "build/${tag}_pose.json" "build/${tag}_chain.npy" "build/${tag}_strap.npz"
"$PY" "$a/xmg_physcheck.py" "build/${tag}_pose.json" "build/${tag}_strap.npz" "phys/${tag}_settle.json"
"$PY" am_append.py "$XMG_BUILD" "build/${tag}_pose.json" "build/${tag}_raw.glb" "strap=build/${tag}_strap.npz" pick=1
"$PY" "$a/ag_pad.py" "build/${tag}_raw.glb" "build/${tag}_pose.json" "build/${tag}_pads.glb"
"$PY" "$a/ag_handfinish.py" "$tag" "build/${tag}_pads.glb" "build/${tag}_shaded.glb"
"$PY" "$a/ag_nails.py" "build/${tag}_shaded.glb" "build/${tag}_nails.glb"
cp "build/${tag}_pose.json" "audit/${tag}_arm_input.json"
"$PY" am_arm_tracks.py "build/${tag}_nails.glb" "audit/${tag}_arm_input.json" "build/${tag}_arm.glb" "build/${tag}_pose.json"
"$PY" "$a/ag_animation.py" "build/${tag}_arm.glb" "build/${tag}_pose.json" "build/${tag}_clip.glb"
"$PY" am_cornea.py "build/${tag}_clip.glb" "build/${tag}_pose.json" "build/$tag.glb"
