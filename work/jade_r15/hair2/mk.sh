#!/bin/bash
# mk.sh TAG [build args] : build.py -> assemble.py -> go.sh (fast loop render + sheets)
cd /home/jade/Documents/vibesong/work/jade_r15/hair2; T=$1; shift
../.venv/bin/python build.py $T "$@" 2>&1 | grep -E "^BUILD|Error|line [0-9]" || exit 1
~/opt/blender-4.5.17-linux-x64/blender -b -P assemble.py -- $T 2>&1 | grep -E "^ASSEMBLED|^Traceback|assemble.py"
./go.sh $T $PWD/out/${T}_hair.blend
