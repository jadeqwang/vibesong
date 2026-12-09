#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
source env.sh
t=$1
grep -q 'window/size/no_focus=true' ../astra_body/ac_jolt/project.godot
mkdir -p ac_jolt
cp ../astra_body/ac_jolt/{check.gd,foot_pairs.gd,project.godot} ac_jolt/
../../.venv/bin/python ac_rom.py "$t" "build/$t.glb" "build/${t}_bare.glb"
engine=$(find "$HOME/opt/godot-4.7.2" -maxdepth 1 -type f -executable | head -1)
export XDG_DATA_HOME="$PWD/tmp/data"
../../../../tools/collab/gpu_yield.sh ./gpu.sh "$engine" --headless --rendering-driver dummy --path ac_jolt -s check.gd -- "$PWD/rom/$t"
../../.venv/bin/python scripts/boots_pair.py "$t"
../../../../tools/collab/gpu_yield.sh ./gpu.sh "$engine" --headless --rendering-driver dummy --path ac_jolt -s foot_pairs.gd -- "$PWD/rom/$t/boot_pairs"
