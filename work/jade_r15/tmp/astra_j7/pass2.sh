#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/tools_env.sh"
mkdir -p tmp/godot
cp -r ../astra_j6/godot/. tmp/godot/
"$py" ../astra_j6/blank.py build/aj7_core_j1c.glb tmp/blank.glb
"$py" ../astra_j6/sleeve_id.py build/aj7_core_j1c.glb tmp/sleeve_id.glb
./render.sh build/aj7_core_j1c.glb audit/body.json audit/aj70 >tmp/body.log 2>&1
./render.sh tmp/blank.glb audit/body.json audit/blank >tmp/blank.log 2>&1
./render.sh tmp/sleeve_id.glb audit/body.json audit/sleeve_id >tmp/sleeve_id.log 2>&1
