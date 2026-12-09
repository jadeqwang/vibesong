#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
"$PY" - <<'PY'
import json
json.dump(json.load(open('build/am60_pose.json'))['place'],open('audit/am60_initial_seat.json','w'))
PY
"$PY" ../astra_guitar/ag_setz.py build/am60.glb build/am60_pose.json audit/am60_initial_seat.json audit/am60_checked_seat.json gap_mm=2.5
"$PY" - <<'PY'
import json,numpy as np
a,b=[json.load(open('audit/am60_'+s+'_seat.json')) for s in ('initial','checked')]
delta=np.linalg.norm(np.subtract(a['C'],b['C']))*1000
print('Resolved seat displacement mm:',delta)
assert delta < .01
PY
