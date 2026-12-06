#!/bin/bash
# r6/s/chintail.sh NEW FROM "fc_fair args" : r6 skin fork chin trial on a finished build: copy FROM's blend + score files, run tools/fc_fair.py with ARGS
# (chin box Taubin) on top, export_base, run15. Only for trials; the merge line goes into mbuild (FACET6).
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; FR=$2; B=~/opt/blender-4.5.17-linux-x64/blender; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
export TMPDIR=$PWD/tmp
cp build/$FR.blend build/$T.blend; for f in shots.json look.json fit.npz; do cp build/${FR}_$f build/${T}_$f; done
nice $B -b build/$T.blend -P ${CHINTOOL:-tools/fc_fair.py} -- $T $3 2>&1 | grep -E "^FCFAIR|^CHINBALL|Error|line [0-9]" | cut -c1-700
nice $B -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | cut -c1-300
nice -n 10 .venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G" | cut -c1-250
