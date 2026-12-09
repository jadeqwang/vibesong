#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
"$PY" handfix.py ../astra_max3/build/am50s.glb build/om42a.glb .92 .10 .07
cmp build/om42a.glb ../opus_max4/build/om42a.glb
"$PY" handfix.py ../astra_max3/build/am59.glb build/am60_base.glb .92 .10 .07
"$PY" hold.py
"$PY" ../astra_guitar/ag_pad.py build/am60_fit.glb build/am60_pose.json build/am60_pad.glb
"$PY" seat.py build/am60_pad.glb build/am60.glb build/am60_strap.npz
