#!/usr/bin/env bash
# Native-world debug stills (full look, motion blur 8 sub-frames like the engine): stills.sh <tag> <frames k1,k2,..> [native_main args]
#   e.g. stills.sh n1 6,30,54,78 --native meadow,tufts,boulders     -> out/<tag>/show/f%04d.png (+ m%04d hero masks)
# GPU: waits for the shared lock /tmp/vibesong-gpu.lock (the 3090 is shared); check nvidia-smi before calling.
set -e; cd "$(dirname "$0")"; TAG=$1; FR=$2; shift 2
# Default (Jade 2026-12-02): native Godot world + behaviour. Old engine-replay path: NATIVE= ./stills.sh ...
NATIVE=${NATIVE-"--native all --bhv native"}
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
GARGS=$(python3 -c "import json,sys;print(json.load(open('look/presets_v7_snapshot.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v8}")   # (v8) PRESET=v8 -> v7 + --feet blend
mkdir -p out/$TAG; T0=$(date +%s)
flock /tmp/vibesong-gpu.lock timeout 3000 $G --position 7680,2160 --path . --fixed-fps 240 -- --cam ${CAM:-show} --out out/$TAG --frames $FR --preroll ${PRE:-2} $NATIVE "$@" $GARGS > out/$TAG/render_${CAM:-show}.log 2>&1
echo "stills $TAG $(( $(date +%s) - T0 )) s"; grep -E "^\[(look|native)\]" out/$TAG/render_${CAM:-show}.log | head -20
