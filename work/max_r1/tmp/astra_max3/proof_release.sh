#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
standing=$(cat release_standing.txt)
./render.sh "$standing" basebody
./gates.sh "$standing" am31 >audit/"$standing"_gate.log 2>&1
./gates.sh am59 am49 >audit/am59_gate.log 2>&1
"$PY" final_views.py
for mode in match eyes detail;do "$PY" playingproof.py am59 "$mode";done
./playing_id.sh
./render.sh am59 gaze_hold
"$PY" gaze.py
"$PY" check_clip.py am59
"$PY" verify_asset.py am59 "$(cat release_shirt.txt)"
"$PY" verify_replay.py > audit/am59_replay.log
./contacts.sh >audit/am59_contacts.log 2>&1
./garments.sh >audit/am59_garments.log 2>&1
"$PY" pixel_overlay.py
"$PY" combined.py am59
"$PY" sheet.py "$standing" am59
