#!/bin/bash
# Restore local, uncommitted renderer assets from the released e work folder.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build phys out tmp proof renders
e=../3d_opus_e
cp -a "$e/godot" .
grep -Fxq 'window/size/no_focus=true' godot/project.godot
cp "$e"/out/{eye_zones.npz,look_b.json,shots.json,tagshots.json,taglook.json,canon.json} out/
cp "$e"/build/pencil_{pink,blue}.glb build/
ln -sfn "$(realpath "$e/phys/node_modules")" phys/node_modules
cp "$e"/{cells.py,ferrules.py,hair_geometry.py,lib3d.py,measure.py,pen_width.py,pencil_fit.py,phys_check.py,place_pencils.py,review_sheet.py,render.sh,score_render.sh} .
cp "$e/phys/pencil_check.mjs" phys/
