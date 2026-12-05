#!/bin/bash
set -eu
D=$(cd "$(dirname "$0")" && pwd)
args=()
if [ -n "${4:-}" ]; then args=(--look "$(realpath "$4")"); fi
exec "$D/../gpu.sh" timeout 150 ~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64 --position 7680,2160 --path "$D" -- --glb "$(realpath "$1")" --shots "$(realpath "$2")" --out "$(realpath -m "$3")" "${args[@]}"
