#!/usr/bin/env bash
# act3 smooth cast: one motion segment skel dump -> takes -> retarget (anim/<seg>_<hero>.glb).
#   tools/build_seg.sh <seg> [to_t]     (needs skel/<seg>.json from tools/dump_skel.mjs; to_t cuts the take, e.g. 93.0 where the engine's
#   3D pass stops for the dance.s1 insert). DESPIKE (deg/s) / SIGMA / MAXACC (m/s^2, root steps) / RSIG (root sigma s) / CANK env
#   override the despike (per hero: DESPIKE_<hero>, RSIG_<hero>). (st) CONTH = skel2take --contact-h (m, default 0.02; st_t1 0.04: the ENTER
#   lunge dips the voxel soles 3 cm under the standing level and sets the ground percentile). drop_a2 as built: DESPIKE_max=600 RSIG_charlie=0.1 tools/build_seg.sh drop_a2 93.0
# Then tools/build_cast.sh (all segments -> configs + headless QA dump + playthru qa).
set -e; cd "$(dirname "$0")/.."; SEG=$1; TO=${2:-}; PY=/home/jade/Documents/vibesong/.venv/bin/python; PT=~/Documents/playthru
$PY tools/r10_skel.py skel/$SEG.json skel/$SEG.skel.json
for h in jade max charlie; do
  DS=$(eval echo \${DESPIKE_$h:-${DESPIKE:-1000}}); RS=$(eval echo \${RSIG_$h:-${RSIG:-0.04}})   # per hero: DESPIKE_max=600 RSIG_charlie=0.1
  $PY $PT/motion/skel2take.py --skel skel/$SEG.skel.json --char $h --map r10_smpl_map.json --out takes/${SEG}_$h.json --max-deg-s $DS --despike-sigma ${SIGMA:-0.03} --max-acc ${MAXACC:-250} --root-sigma $RS --contact-ankle ${CANK:-0.12} --contact-h ${CONTH:-0.02} ${TO:+--to $TO} | cut -c1-200
  $PY $PT/motion/retarget.py --char ../common/characters/$h.glb --take takes/${SEG}_$h.json --out anim/${SEG}_$h.glb --clip ${SEG}_$h --align none --place world --world_ground 0.0 --ground 0.0 | tail -1 | cut -c1-200
done
