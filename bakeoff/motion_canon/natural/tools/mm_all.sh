#!/usr/bin/env bash
# tools/mm_all.sh <cand>: motion-match the three heroes of candidate <cand> (scripts/<cand>_<hero>.json) -> takes/<cand>_<hero>.json
cd "$(dirname "$0")/.."; C=~/.cache/playthru/mocap; PY=/home/jade/Documents/vibesong/.venv/bin/python
declare -A ST=([jade]=${JADE_STYLE:-Elated} [max]=${MAX_STYLE:-Proud} [charlie]=${CHARLIE_STYLE:-Neutral})
for h in jade max charlie; do s=${ST[$h]}; db="$C/100style_r3/${s}_FW.bvh $C/100style_r3/${s}_FR.bvh $C/100style_r3/${s}_ID.bvh"
  [ -f $C/100style_tr/${s}_TR1.bvh ] && db="$db $C/100style_tr/${s}_TR1.bvh"
  echo "== $1 $h ($s)"; $PY ~/Documents/playthru/motion/mm_search.py --db $db --script scripts/$1_$h.json --out-take takes/$1_$h.json --out-tm takes/$1_$h.tm.json --report takes/$1_$h.report.json --cuts $C/100style_tr/Frame_Cuts.csv || exit 1
done
