#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
style=$1
suffix=""; [[ $style != guitar ]] || suffix=g
"$PY" sweep.py "tmp/${style}_fit.glb" "tmp/${style}_ease.glb" 5 > "audit/${style}_ease.log"
"$PY" fair.py "tmp/${style}_ease.glb" "tmp/${style}_smooth.glb" > "audit/${style}_smooth.log"
"$PY" roll.py "tmp/${style}_smooth.glb" "build/am77${suffix}.glb" "$style"
"$PY" ease_roll.py "build/am77${suffix}.glb" "build/am78${suffix}.glb" 5 > "audit/am78${suffix}_fit.log"
