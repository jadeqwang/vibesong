#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
"$PY" sculpt.py
if [[ ${REFIT:-0} == 1 ]]; then
    systemd-run --user --scope --quiet -p MemoryMax=3G "$PY" fit_c2.py out/hair_f.npz ../3d_opus_e/out/pens_e.json out/pens_f.json 1.4
fi
"$PY" place_pencils.py out/pens_f.json
"$PY" ferrules.py out/pens_f.json
"$PY" build_f.py
