#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
for s in '' g;do
    ln -sfn "../../astra_max7/build/eyes_am70$s.glb" "build/eyes_am70$s.glb"
    "$PY" tailoring.py "$s"
    "$PY" motion_fit.py "am90$s"
    "$PY" seat_buttons.py "am90$s"
done
"$PY" hold_proxy.py embed build/eyes_am70g.glb build/am90g.glb
"$PY" proof.py
