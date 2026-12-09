#!/bin/bash
# Called from the yield-gated render.sh one directory up.
set -eu -o pipefail
viewer_dir="$(cd "$(dirname "$0")" && pwd)"
export TMPDIR="$viewer_dir/../tmp"
mkdir -p "$TMPDIR"
look_args=()
if [[ -n "${4:-}" ]]; then look_args=(--look "$(realpath "$4")"); fi
flock /tmp/vibesong-gpu.lock timeout 900 ~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64 \
  --position 7680,2160 --path "$viewer_dir" -- --glb "$(realpath "$1")" \
  --shots "$(realpath "$2")" --out "$(realpath -m "$3")" "${look_args[@]}" 2>&1 |
  awk 'NF && !/Godot Engine|Vulkan|OpenGL|Shader parameter/ {print}'
