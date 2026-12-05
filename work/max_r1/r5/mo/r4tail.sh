#!/bin/bash
# r4tail.sh TAG : re-run the end of mbuild.sh on an existing TAG (texture already through texfill): [JAWUV: jawpaint] -> apply_fit -> add_xkeys -> export_base -> run15
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; export TMPDIR=$PWD/tmp HAIRBLEND=${HAIRBLEND:-$PWD/hair2/hair.blend} HAIRLOOK=${HAIRLOOK:-$PWD/hair2/look.json}
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
[ -n "$JAWUV" ] && [ -z "$NOJAWPAINT" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/jawpaint.py $T $JAWPAINTARGS 2>&1 | grep -E "^JAWPAINT|Error|line [0-9]"
[ -n "$MOUTH5" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/mo_opencard.py $T 2>&1 | grep -E "^MO|Error|line [0-9]"   # r5 mo: open-mouth decal card (frozen n9 sing shot)
nice ~/opt/blender-4.5.17-linux-x64/blender -b build/m1.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$MOUTH5" ] && nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/mo_mouth.py -- $T $MO_ARGS 2>&1 | grep -E "^MO|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r5 mo
[ -f build/${T}_xkeys.npz ] && nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$JAWSUB" ] && nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/jawsub.py -- $T $JAWSUBARGS 2>&1 | grep -E "^JAWSUB|Error|line [0-9]" | cut -c1-400
nice ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
nice -n 10 .venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G" | cut -c1-250
