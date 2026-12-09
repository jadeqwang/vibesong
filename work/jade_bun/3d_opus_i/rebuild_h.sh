#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
"$PY" sculpt_h.py
if [[ ${REFIT:-0} == 1 ]]; then
    OCC=1 NTRY=18000 systemd-run --user --scope --quiet -p MemoryMax=2900M "$PY" fit_h.py out/hair_h.npz ../3d_astra_f/out/pens_f.json out/pens_h.json 1.4
fi
"$PY" place_pencils.py out/pens_h.json
"$PY" ferrules.py out/pens_h.json
"$PY" build_h.py
