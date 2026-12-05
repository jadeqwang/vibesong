#!/bin/bash
# r5/fc/tail2.sh TAG "JAWSUBARGS" "fc_fair args|none" [BASE=M2] : copy BASE's files to TAG, re-run apply_fit -> mo_mouth -> add_xkeys -> jawsub ARGS -> fc_fair -> export_base -> run15
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; JA=$2; A=$3; BS=${4:-M2}; source r5/merge/env.sh; export TMPDIR=$PWD/tmp HAIRBLEND=$PWD/hair2/hair.blend HAIRLOOK=$PWD/hair2/look.json
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'; B=~/opt/blender-4.5.17-linux-x64/blender
for f in build/${BS}_*; do cp $f build/${T}${f#build/${BS}}; done; rm -f build/${T}.blend build/${T}.blend1 build/${T}.glb
nice $B -b build/m1.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|Error|line [0-9]" | grep -v "$F" | cut -c1-300
nice $B -b build/$T.blend -P tools/mo_mouth.py -- $T $MO_ARGS 2>&1 | grep -E "^MO|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -f build/${T}_xkeys.npz ] && nice $B -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
nice $B -b build/$T.blend -P tools/jawsub.py -- $T $JA 2>&1 | grep -E "^JAWSUB|Error|line [0-9]" | cut -c1-600
[ "$A" != "none" ] && nice $B -b build/$T.blend -P tools/fc_fair.py -- $T $A 2>&1 | grep -E "^FCFAIR|Error|line [0-9]" | cut -c1-900
nice $B -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
nice -n 10 .venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G" | cut -c1-250
