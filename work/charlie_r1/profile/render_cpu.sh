#!/bin/bash
# Same Godot project, frozen renderer settings and shader. Local Vulkan software ICD.
set -eu
cd "$(dirname "$0")/.."
tag=$1
shots=$2
dest=$3
mkdir -p "$dest"
VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.json LP_NUM_THREADS=4 nice -n 10 timeout 160 "$HOME/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64" --position 7680,2160 --path godot -- --glb "$PWD/build/$tag.glb" --shots "$PWD/$shots" --out "$PWD/$dest" --look "$PWD/build/${tag}_look.json"
