#!/bin/bash
# g8.sh TAG [k=v ...] : r8 CPU-only loop: gen.py -> out/TAG_hair.blend/.npz -> cpu8.py (edge probe + id maps out/TAG_cpu_*.png). No GPU.
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; . ./env8.sh; T=$1; shift
nice ~/opt/blender-4.5.17-linux-x64/blender -b -P gen.py -- $T "$@" 2>&1 | grep -E "^GEN|^EARPUSH|Error:|^  File \"/home/jade/Doc"
V=$V nice ../.venv/bin/python cpu8.py $T 2>&1 | grep -v Warn
