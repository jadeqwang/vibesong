#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
"$PY" measure.py renders/f out/hair_f.npz out/pens_f.json > renders/f/measure.log
"$PY" pen_width.py renders/f out/pens_f.json
"$PY" phys_check.py out/hair_f.npz
"$PY" check_fit.py out/hair_f.npz > out/fit_f.json
"$PY" core_check.py
"$PY" seat_check.py
"$PY" mesh_check.py
"$PY" tip_check.py
"$PY" jacket_face.py
