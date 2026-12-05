#!/bin/bash
# r19 build: NOEAR=1 ./prep18.sh TAG && .venv/bin/python tools/sculpt19.py TAG && HAIRLOOK=$PWD/build/hair3_look_snap_f13.json HAIRBLEND=$PWD/build/hair3_snap_f13.blend ./build19.sh TAG eyes=1,0 closedcards
# = build17 + eyebake19 (clean sphere eyeball, lid-shadow layer, gaze re-solve) after export_fit; optional steps appear below as they are adopted
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; shift
export HAIRLOOK=${HAIRLOOK:-$PWD/build/hair3_look_snap_f13.json} HAIRBLEND=${HAIRBLEND:-$PWD/build/hair3_snap_f13.blend}   # current hair snapshot (round 5, f13)
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
[ -z "$NOEARSCULPT" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/earsculpt.py $T 2>&1 | grep -E "^EARSCULPT|Error|line [0-9]" | cut -c1-300
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/export_fit.py $T 2>&1 | grep -E "^EXPORT|Error|line [0-9]"
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/eyepaint.py $T fresh "$@" 2>&1 | grep -E "^EYEPAINT|Error|line [0-9]"
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/viewpaint.py $T 2>&1 | grep -E "^VIEWPAINT neck|Error|line [0-9]"
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/sidecard.py $T 2>&1 | grep -E "^SIDECARD|Error|line [0-9]"
[ -f tools/nosepaint.py ] && [ -z "$NONOSE" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/nosepaint.py $T 2>&1 | grep -E "^NOSEPAINT|Error|line [0-9]"
~/opt/blender-4.5.17-linux-x64/blender -b ../jade_r13_mh/build/jade_r13d.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|^LASH|Error|line [0-9]" | grep -v "$F" | cut -c1-400
[ -f build/${T}_xkeys.npz ] && ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -z "$NOJAWSUB" ] && ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/jawsub.py -- $T $JAWSUB 2>&1 | grep -E "^JAWSUB|Error|line [0-9]" | grep -v "$F" | cut -c1-400
~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
.venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G"
