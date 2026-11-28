#!/usr/bin/env bash
# Godot debug stills: gstill.sh <cam> <frame> <mode...>  -> out/gstill/<cam>/f<frame>_<mode>.png (no motion blur)
cd "$(dirname "$0")"; G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
GARGS=$(python3 -c "import json;print(json.load(open('look/presets_v7_snapshot.json'))['v7']['gargs'])")
CAM=$1; F=$2; shift 2
for M in "$@"; do timeout 600 $G --path . --fixed-fps 240 -- --cam $CAM --out out/gstill --frames $F:$((F+1)) --nsub 1 --preroll 4 --mode $M $EXTRA $GARGS > out/gstill_$M.log 2>&1; done
