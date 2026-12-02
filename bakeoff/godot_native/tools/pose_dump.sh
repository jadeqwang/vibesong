#!/usr/bin/env bash
# QA pose dump of the native clip's heroes (tools/native_pose_dump.gd): pose_dump.sh <tag> [native_main args] -> out/<tag>/native.pose.json
# PRESET=v7|v8 (default v8) like render_clip.sh. GPU lock /tmp/vibesong-gpu.lock. Windowed (strap v2 skin bake needs a renderer).
set -e; cd "$(dirname "$0")/.."; TAG=$1; shift
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
GARGS=$(python3 -c "import json,sys;print(json.load(open('look/presets_v7_snapshot.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v8}")
mkdir -p out/$TAG; T0=$(date +%s)
flock /tmp/vibesong-gpu.lock timeout 3000 $G --position 7680,2160 --path . --fixed-fps 240 res://tools/native_pose_dump.tscn -- --cam show --out out/$TAG --frames ${FRAMES:-0:150} --oracle 0 --dump out/$TAG/native.pose.json "$@" $GARGS > out/$TAG/dump.log 2>&1
echo "$TAG pose dump $(( $(date +%s) - T0 )) s"; grep -E "physics landing|\[dump\]|SCRIPT ERROR" out/$TAG/dump.log
