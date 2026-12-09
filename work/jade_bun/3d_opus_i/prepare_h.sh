#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
f=../3d_astra_f
g=../3d_opus_g
mkdir -p build phys out tmp proof renders
cp -a "$f/godot" .
grep -Fxq 'window/size/no_focus=true' godot/project.godot
cp "$f"/out/{eye_zones.npz,look_b.json,shots.json,tagshots.json,taglook.json,canon.json,hair_f_knot.json} out/
cp "$f"/build/pencil_{pink,blue}.glb build/
ln -sfn "$(realpath "$f/phys/node_modules")" phys/node_modules
cp "$f/phys/pencil_check.mjs" phys/
cp "$f"/{lib3d.py,pencil_fit.py,hair_geometry.py,pixel_proof_d.py,measure.py,review_sheet.py,place_pencils.py,ferrules.py,cells.py,phys_check.py,pen_width.py} .
cp "$g/check_fit.py" .
