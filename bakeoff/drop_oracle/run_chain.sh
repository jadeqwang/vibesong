#!/usr/bin/env bash
# drop_oracle chain (engine-side ORACLE export for the native act3.drop port, 86.4-88.033 = shots A1 + A1F; engine/checkpoints/native_drop_a1.md).
# usage: ./run_chain.sh [steps...]  steps: export maps bursts prep (default all). Takes the shared GPU lock per engine step (never wrap this in flock).
set -e; cd "$(dirname "$0")"; R=$(pwd)
FROM=${FROM:-86.4}; TO=${TO:-88.033}; W=${W:-world}
STEPS=${*:-export maps bursts prep}
LP=${LP:-}   # (v2) log-file prefix (parallel units)
TMIN=${TMIN:-$(python3 -c "print(min(86.38, $FROM-0.01))")}   # (a2) windowed prep starts at the export's first frame (world: 86.38)
has() { [[ " $STEPS " == *" $1 "* ]]; }
ts() { date +%H:%M:%S; }
L="flock /tmp/vibesong-gpu.lock"
if has export; then T=$(date +%s); $L node tools/export_world.mjs --out $W --from $FROM --to $TO > out/${LP}export.log 2>&1; echo "$(ts) export $(( $(date +%s)-T )) s: $(tail -1 out/${LP}export.log)"; fi
if has maps;   then T=$(date +%s); FROM=$FROM TO=$TO $L node tools/dump_maps.mjs $W > out/${LP}maps.log 2>&1; echo "$(ts) maps $(( $(date +%s)-T )) s: $(tail -1 out/${LP}maps.log)"; fi
if has bursts; then T=$(date +%s); FROM=$FROM TO=$TO $L node tools/dump_bursts.mjs $W/bursts.json > out/${LP}bursts.log 2>&1; echo "$(ts) bursts $(( $(date +%s)-T )) s: $(tail -1 out/${LP}bursts.log)"; fi
if has prep;   then TMIN=$TMIN TMAX=$(python3 -c "print($TO+0.01)") python3 tools/filter_vis.py $W > out/${LP}prep.log 2>&1; TMIN=$TMIN TMAX=$(python3 -c "print($TO+0.01)") python3 tools/tracks.py $W >> out/${LP}prep.log 2>&1; /home/jade/Documents/vibesong/.venv/bin/python tools/prep_godot.py $W >> out/${LP}prep.log 2>&1; echo "$(ts) prep: $(tail -3 out/${LP}prep.log | tr '\n' ' ')"; fi
echo "$(ts) CHAIN DONE"
