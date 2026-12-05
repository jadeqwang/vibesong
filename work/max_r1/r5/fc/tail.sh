#!/bin/bash
# r5/fc/tail.sh TAG [fc_fair args | none] [BASE=M2] : copy BASE's finished build (post-jawsub blend) to TAG, run tools/fc_fair.py ARGS, export_base, run15.
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; A=$2; BS=${3:-M2}; export TMPDIR=$PWD/tmp HAIRBLEND=$PWD/hair2/hair.blend HAIRLOOK=$PWD/hair2/look.json
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'; B=~/opt/blender-4.5.17-linux-x64/blender
for f in build/${BS}_* build/${BS}.blend build/${BS}.glb; do cp $f build/${T}${f#build/${BS}}; done; rm -f build/${T}.blend1
[ "$A" != "none" ] && nice $B -b build/$T.blend -P tools/fc_fair.py -- $T $A 2>&1 | grep -E "^FCFAIR|Error|line [0-9]" | cut -c1-900
nice $B -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
nice -n 10 .venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G" | cut -c1-250
