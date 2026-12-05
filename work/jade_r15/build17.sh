#!/bin/bash
# r18 final build: NOEAR=1 ./prep18.sh TAG && HAIRLOOK=... HAIRBLEND=... ./build17.sh TAG eyes=1,0 closedcards
# build17.sh TAG [eyepaint args] : r17 build = export_fit -> eyepaint (authored eye region + cards) -> apply_fit -> add_xkeys -> export_base -> full-face metric
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp; mkdir -p $TMPDIR   # r20: /tmp tmpfs is full, scratch on disk
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; shift
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/export_fit.py $T 2>&1 | grep -E "^EXPORT|Error|line [0-9]"
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/eyepaint.py $T fresh "$@" 2>&1 | grep -E "^EYEPAINT|^eye|Error|line [0-9]"
[ -n "$EYETEX" ] && .venv/bin/python tools/eyetex.py $T 2>&1 | grep -E "^EYETEX|Error|line [0-9]"
[ -z "$NOSIDE" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/viewpaint.py $T 2>&1 | grep -E "^VIEWPAINT|Error|line [0-9]"
[ -z "$NOSIDE" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/sidecard.py $T 2>&1 | grep -E "^SIDECARD|Error|line [0-9]"
~/opt/blender-4.5.17-linux-x64/blender -b ../jade_r13_mh/build/jade_r13d.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|^LASH|Error|line [0-9]" | grep -v "$F" | cut -c1-400
[ -f build/${T}_xkeys.npz ] && ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
.venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G"
