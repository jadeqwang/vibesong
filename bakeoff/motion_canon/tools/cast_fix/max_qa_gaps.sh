#!/usr/bin/env bash
# cast_fix mc2 (Max): windowed (renderer) pose dump of a candidate with strap.qa_gaps on (signed strap-to-skinned-torso gaps through
# PlaythruStrapSurface), 30 fps -> out/<cand>_qg.pose.json + playthru QA out/qa_<cand>_qg.md. Takes the GPU lock.
set -e; cd "$(dirname "$0")/../.."; C=$1; PY=/home/jade/Documents/vibesong/.venv/bin/python; PT=~/Documents/playthru
$PY - "$C" <<'P'
import json, sys
c = sys.argv[1]; k = json.load(open(f'cast/{c}.json')); k['instrument'].setdefault('strap', {})['qa_gaps'] = True
json.dump(k, open(f'cast/{c}_qg.json', 'w'), indent=1)
r = json.load(open(f'godot/run_{c}.json')); r['characters'] = [f'../cast/{c}_qg.json']; json.dump(r, open(f'godot/run_{c}_qg.json', 'w'), indent=1)
P
cd godot; flock /tmp/vibesong-gpu.lock timeout 900 ../tools/godotw.sh --path . --resolution 320x180 --fixed-fps 30 -- --run run_${C}_qg.json --fps 30 --dump ../out/${C}_qg.pose.json --surf_every 2 > ../out/${C}_qg.dump.log 2>&1; cd ..
grep -E "SCRIPT ERROR|Parse Error" out/${C}_qg.dump.log | head -3 || true
$PY $PT/qa/run.py out/${C}_qg.pose.json --project /home/jade/Documents/vibesong --out out/qa_${C}_qg > /dev/null 2>&1 || true
grep -E "strap_" out/qa_${C}_qg.md | grep -v thresholds
