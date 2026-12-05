#!/bin/bash
# run.sh TAG [k=v ...] : fix + flat preview
cd /home/jade/Documents/vibesong/work/jade_r15/hair
~/opt/blender-4.5.17-linux-x64/blender -b ../build/jade_r15.blend -P fix.py -- "$@" 2>&1 | grep -E "^FIX|Error|Traceback|line [0-9]"
../.venv/bin/python prev.py $1
