#!/bin/bash
# Restore local copies of the shared relay tools and inputs from the immutable records.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p sources out build tmp/aj6/bin phys proof renders
if [[ ! -d godot ]]; then cp -r ../3d_opus/godot .; fi
for helper in build.py cells.py lib3d.py measure.py pen_width.py pencil_fit.py render.sh review_sheet.py score_render.sh; do
    if [[ ! -e "$helper" ]]; then cp "../3d_opus/$helper" .; fi
done
cp ../3d_opus/phys/pencil_check.mjs phys/
ln -snf "$(realpath ../3d_opus/phys/node_modules)" phys/node_modules
cp ../3d_opus/trial/kc9.npz sources/c.npz
cp ../3d_astra/out/hair_final.npz sources/b.npz
cp ../3d_opus/out/{pencils.npz,pens_kc9.json,hair_streak.png} out/
