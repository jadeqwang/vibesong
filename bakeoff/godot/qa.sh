#!/usr/bin/env bash
# headless 120 Hz dump + QA: qa.sh <tag>  -> out/<tag>/godot.pose.json, bakeoff/qa/out/godot_<tag>.{md,json}
cd "$(dirname "$0")"; G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64; mkdir -p out/$1
# (v7) GARGS unset -> preset ${PRESET:-v8} from presets.json (GARGS="" = bare flags); --strap v2 needs a windowed dump -> HEADLESS= implied
if [ -z "${GARGS+x}" ]; then GARGS=$(python3 -c "import json,sys; print(json.load(open('presets.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v8}"); echo "preset ${PRESET:-v8}: $GARGS"; fi
if [ -z "${HEADLESS+x}" ] && [[ " $GARGS " == *" --strap v2 "* ]]; then HEADLESS=; fi
$G ${HEADLESS---headless} --path . --fixed-fps 120 -- --fps 120 --cam show --from 81.4 --to 86.38 --preroll 0.2 --dump out/$1/godot.pose.json --surf_every 4 ${GARGS:-} > out/$1/dump.log 2>&1
grep -A3 "SCRIPT ERROR\|Parse Error" out/$1/dump.log | head -20
cd ../..; .venv/bin/python bakeoff/qa/check.py bakeoff/godot/out/$1/godot.pose.json --to 86.38 --out bakeoff/qa/out/godot_$1 | tail -1
