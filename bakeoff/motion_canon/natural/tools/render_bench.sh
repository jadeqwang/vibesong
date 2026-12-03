#!/usr/bin/env bash
# natural/tools/render_bench.sh <cand> [cast dir rel. to motion_canon, default natural/cast/<cand>]: bench close-up (same front camera as
# out/rb2_drop_*) 86.4-88.033, 960x540 + song -> natural/out/bench_<cand>/front.mp4
cd "$(dirname "$0")/../.."; PT=~/Documents/playthru; C=${1}; CAST=${2:-natural/cast/$C}
python3 - "$C" "$CAST" <<'PY'
import json, sys
r = json.load(open('godot/run_drop_rec.json')); c, cast = sys.argv[1], sys.argv[2]
r['_doc'] = f'drop first stretch on the bench floor, natural candidate {c}'
r['characters'] = [f'../{cast}/{h}.json' for h in ('max', 'charlie', 'jade')]
json.dump(r, open(f'godot/run_nat_{c}.json', 'w'), indent=1)
PY
PLAYTHRU_GODOT=$PWD/tools/godotw.sh timeout 900 flock /tmp/vibesong-gpu.lock $PT/godot/tools/render.sh --path godot --out natural/out/bench_$C --cams front --from 86.4 --to 88.033 --fps 30 --resolution 960x540 --preroll 0.4 --audio "/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3" -- --run $PWD/godot/run_nat_$C.json --from 86.4 --to 88.033 > natural/out/bench_$C.log 2>&1
echo "exit $? -> natural/out/bench_$C/front.mp4"; grep -c "SCRIPT ERROR" natural/out/bench_$C.log
