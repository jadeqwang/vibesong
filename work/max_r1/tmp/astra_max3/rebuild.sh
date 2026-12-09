#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
old=../astra_max2/build
# Recreate the narrow sleeve seam and its two original-texture transfer trials.
for pair in 'am31 am50' 'am49 am51'; do read -r from to <<< "$pair"; "$PY" sleeve_slice.py "$old/$from.glb" "build/$to.glb"; done
for pair in 'am31 am55' 'am49 am56'; do read -r from to <<< "$pair"; "$PY" sleeve.py "$old/$from.glb" "build/$to.glb"; done
"$PY" grain.py build/am55.glb build/am57.glb
"$PY" grain.py build/am56.glb build/am58.glb build/am57.glb
"$PY" stripe_field.py build/am55.glb build/am57b.glb
"$PY" stripe_field.py build/am56.glb build/am58b.glb build/am57b.glb
"$PY" silhouette.py "$old/am31.glb" build/am50s.glb
"$PY" silhouette.py "$old/am49.glb" build/am51s.glb
"$PY" eyes.py "$old/am49.glb" build/am52.glb
"$PY" stance.py "$old/am49.glb" am53
# The corner recipe samples the skin exposed when only r6q34_r1 is hidden.
if [[ ! -s audit/probeb/line/r6q34_r1.png ]]; then
    "$PY" probe.py b
    ./render.sh probeb line
fi
"$PY" corner.py "$old/am49.glb" build/am54.glb
shirt=$(cat release_shirt.txt)
"$PY" release.py "$shirt"
"$PY" check_clip.py am59
