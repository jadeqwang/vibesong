#!/usr/bin/env bash
# act3 smooth cast: skel dump -> takes -> retarget -> cast configs -> headless QA dump + playthru qa, for one segment.
#   tools/build_seg.sh <seg> [qa_tag]     (needs skel/<seg>.json from tools/dump_skel.mjs). DESPIKE / SIGMA env override the despike.
set -e; cd "$(dirname "$0")/.."; SEG=$1; TAG=${2:-$1}; PY=/home/jade/Documents/vibesong/.venv/bin/python; PT=~/Documents/playthru
$PY tools/r10_skel.py skel/$SEG.json skel/$SEG.skel.json
for h in jade max charlie; do
  $PY $PT/motion/skel2take.py --skel skel/$SEG.skel.json --char $h --map r10_smpl_map.json --out takes/${SEG}_$h.json --max-deg-s ${DESPIKE:-1500} --despike-sigma ${SIGMA:-0.02} | cut -c1-300
  $PY $PT/motion/retarget.py --char ../common/characters/$h.glb --take takes/${SEG}_$h.json --out anim/${SEG}_$h.glb --clip ${SEG}_$h --align none --place world --world_ground 0.0 --ground 0.0 | tail -1 | cut -c1-160
done
$PY tools/make_cast.py $SEG
cd ../godot_native; G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
T0=$($PY -c "import json;print(json.load(open('../act3_cast/takes/${SEG}_jade.json'))['t0'])"); T1=$($PY -c "import json;d=json.load(open('../act3_cast/takes/${SEG}_jade.json'));print(d['t0']+(len(d['P'])-1)/d['fps'])")
timeout 900 $G --headless --path . res://tools/act3_cast_dump.tscn -- --cast ../act3_cast/cast --from $T0 --to $T1 --dump out/act3_cast/$TAG.pose.json > out/act3_cast/$TAG.log 2>&1
$PY $PT/qa/run.py out/act3_cast/$TAG.pose.json --project /home/jade/Documents/vibesong --out out/act3_cast/qa_$TAG > /dev/null 2>&1
grep -E "^\| (c feet|d pops)" out/act3_cast/qa_$TAG.md; grep -E "  - (FAIL|WARN) t" out/act3_cast/qa_$TAG.md | head
