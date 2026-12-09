#!/bin/bash
# Populate private runtime files from the existing Opus C3 workspace.
set -eu
cd "$(dirname "$0")"
P=../opus_c3
mkdir -p build metric/out view tmp
for f in "$P"/*.py "$P"/*.so "$P"/{ac_look.json,seg_body_turn.npz,xcc_cam2.json,gpu.sh,r_oc02,r_oc02id,r_ac09id,r_ac18id,male}; do
    dest=$(basename "$f")
    case "$dest" in ac_run15.py|ac_masked.py) continue ;; esac
    if [[ ! -e $dest ]]; then ln -s "$f" "$dest"; fi
done
for name in ac00.glb ac09.glb ac_body4_shots.json oc02.glb oc02_bare.glb ac18_body4.json ac09_romshots.json oc01_romshots.json; do
    ln -sfn "../../opus_c3/build/$name" "build/$name"
done
ln -sfn ../../../metric/ref metric/ref
ln -sfn ../../../opus_c3/metric/out/oc02 metric/out/oc02
grep -q 'window/size/no_focus=true' "$P/godot/project.godot"
cp -a "$P/godot" .
cp "$P/tmp/all8boot.json" tmp/
python3 - <<'PY'
import json
from pathlib import Path
p=Path('../opus_c3/build')
shots=sum([json.loads((p/f'oc02_{s}.json').read_text()) for s in ['render','render_expr']],[])
Path('tmp/portraits.json').write_text(json.dumps(shots))
PY
