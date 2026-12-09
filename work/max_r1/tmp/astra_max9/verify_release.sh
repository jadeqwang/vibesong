#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
if [[ ! -d tmp/viewer ]];then cp -a ../astra_hair/godot tmp/viewer;fi
grep -qx 'window/size/no_focus=true' tmp/viewer/project.godot
"$PY" cameras.py
for tag in am90g eyes_am70g;do cp ../astra_max5/audit/am60_match.json "audit/${tag}_match.json";done
./render.sh eyes_am70 basebody
./render.sh eyes_am70g match
./render.sh eyes_am70 detail
./render.sh eyes_am70g detail
"$PY" isolate.py
"$PY" verify_views.py
"$PY" proof.py
"$PY" jaw.py
for tag in am90 am90g;do "$PY" check_fit.py "$tag" 32;done
./hold.sh
./hold_authoritative.sh
"$PY" above_pixels.py
"$PY" inside_leaf.py
