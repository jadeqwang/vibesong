#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/sleeve_env.sh"
trial=$1
src=$2
tag=$3
atlas=tmp/sleeve_atlas_$trial.png
if [[ ! -s $atlas ]]; then
    "$PY" sleeve_phase.py ../opus_max4/build/om42a.glb "$atlas" "$trial"
fi
"$PY" sleeve_cut.py "$src" "build/$tag.glb" "$trial" "$atlas"
