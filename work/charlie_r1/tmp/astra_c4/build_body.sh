#!/bin/bash
# Rebuild the blind-winning physical edits. The pose file is selected separately.
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
p=../../.venv/bin/python
mkdir -p build tmp/body_stage
d=tmp/body_stage
"$p" torso/fit.py seat build/oc02.glb "$d/seat.glb"
"$p" torso/fit.py seat build/oc02_bare.glb build/ac4y_bare.glb
"$p" torso/band.py "$d/seat.glb" "$d/hem.glb" torso/params_band.json
"$p" sleeve/ac43.py "$d/hem.glb" "$d/sleeve.glb"
"$p" sleeve/ac47.py "$d/sleeve.glb" "$d/stitched.glb"
"$p" shoes/refine.py build/ac4y.glb "$d/stitched.glb"
