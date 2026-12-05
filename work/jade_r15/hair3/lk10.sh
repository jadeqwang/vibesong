#!/bin/bash
# lk10.sh NAME 'k=v;k=v' [GLBTAG] : r10 look / shader test. Renders out/GLBTAG.glb (default k0q = i20 on q8) with the PRIVATE viewer copy godot10 (shader experiments never touch the shared ../godot) and out/look8_q8.json + hair overrides
# -> out/lk_NAME/ (front, q34_l, profiles), prints tone10 stats. render.sh takes the GPU lock itself.
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; G=${3:-k0q}
../.venv/bin/python mklook8.py q8 "${HL:-}" "$2" out/lk_$1.json >/dev/null
nice godot10/render.sh out/$G.glb ${SH:-shots_l10.json} out/lk_$1 out/lk_$1.json | grep -iE "error|fail" | head -5
../.venv/bin/python tone10.py out/lk_$1
