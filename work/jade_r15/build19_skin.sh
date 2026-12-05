#!/bin/bash
# r19 skin build = build17.sh + tools/tonefix.py after sidecard.py (skin tone low-frequency correction + grain/sheen look keys). NOTONE=1 skips it; TONEARGS='k=v ..' passes args.
# NOEAR=1 ./prep18.sh TAG && HAIRLOOK=... HAIRBLEND=... ./build19_skin.sh TAG eyes=1,0 closedcards
# build17.sh TAG [eyepaint args] : r17 build = export_fit -> eyepaint (authored eye region + cards) -> apply_fit -> add_xkeys -> export_base -> full-face metric
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; shift
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/export_fit.py $T 2>&1 | grep -E "^EXPORT|Error|line [0-9]"
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/eyepaint.py $T fresh "$@" 2>&1 | grep -E "^EYEPAINT|^eye|Error|line [0-9]"
[ -n "$EYETEX" ] && .venv/bin/python tools/eyetex.py $T 2>&1 | grep -E "^EYETEX|Error|line [0-9]"
[ -z "$NOSIDE" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/viewpaint.py $T 2>&1 | grep -E "^VIEWPAINT|Error|line [0-9]"
[ -z "$NOSIDE" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/sidecard.py $T 2>&1 | grep -E "^SIDECARD|Error|line [0-9]"
[ -z "$NOTONE" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/tonefix.py $T $TONEARGS 2>&1 | grep -E "^TONEFIX|Error|line [0-9]"
~/opt/blender-4.5.17-linux-x64/blender -b ../jade_r13_mh/build/jade_r13d.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|^LASH|Error|line [0-9]" | grep -v "$F" | cut -c1-400
[ -f build/${T}_xkeys.npz ] && ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
.venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G"
