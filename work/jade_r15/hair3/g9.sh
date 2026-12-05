#!/bin/bash
# g9.sh TAG [k=v ...] : r9 = g8.sh on face build ${BASE8:-q8} (gen.py + CPU probe, no GPU)
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; export BASE8=${BASE8:-q8}; . ./env8.sh; T=$1; shift
nice ~/opt/blender-4.5.17-linux-x64/blender -b -P gen.py -- $T "$@" 2>&1 | grep -E "^GEN|^EARPUSH|Error:|^  File \"/home/jade/Doc"
V=$V nice ../.venv/bin/python cpu8.py $T 2>&1 | grep -v Warn
