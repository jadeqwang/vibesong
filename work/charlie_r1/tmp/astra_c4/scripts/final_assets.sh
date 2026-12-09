#!/bin/bash
# Install the separately judged ringlet image onto the proven body and fixed poses.
set -eu
cd "$(dirname "$0")/.."; source env.sh
hair=$1
../../.venv/bin/python scripts/transfer_hair.py build/ac4y.glb "build/$hair.glb" build/ac4z.glb
cp build/ac4y_views.json build/ac4z_views.json
cp build/ac4y_body4.json build/ac4z_body4.json
# The bare is the physical ROM reference, matching the seat edit on the body tag.
ln -sfn ac4y_bare.glb build/ac4z_bare.glb
../../.venv/bin/python scripts/verify_head_material.py build/ac4y.glb build/ac4z.glb ac4z.material.json
