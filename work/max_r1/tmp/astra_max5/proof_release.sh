#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
./render.sh am60 match
./contacts.sh > audit/am60_contacts.log 2>&1
./garments.sh > audit/am60_garments.log 2>&1
./gates.sh am60 am59 > audit/am60_gates.log 2>&1
./reseat_check.sh > audit/am60_guitar_seat.log
"$PY" check_clip.py am60
./playing_id.sh > audit/am60_playing_id.log 2>&1
./render.sh am60 detail
"$PY" validate_hold.py > audit/am60_prop_check.json
ln -f build/om42a.glb build/om42a_check.glb
./gates.sh om42a_check om42a > audit/om42a_release_gate.log 2>&1
"$PY" sheet.py om42a am60
sha256sum -c audit/release.sha256
