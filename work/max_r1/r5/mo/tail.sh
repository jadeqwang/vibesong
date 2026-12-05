#!/bin/bash
# r5/mo/tail.sh TAG [norun] : n9 tail with the mouth branch. Copies build/n9_* (n9 = lead r4 deliverable) to TAG, then apply_fit -> [MOUTH5: r5/mo/mo_mouth.py] -> add_xkeys -> jawsub -> export_base
#   -> run15 neutral + run15 expressions (n9's solved expression shots, so expression scores compare like for like). Texture = n9's final texture (NOJAWPAINT).
cd /home/jade/Documents/vibesong/work/max_r1; source ./r4env.sh; T=$1; export TMPDIR=$PWD/tmp HAIRBLEND=${HAIRBLEND:-$PWD/hair2/hair.blend} HAIRLOOK=${HAIRLOOK:-$PWD/hair2/look.json}
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'; BL=~/opt/blender-4.5.17-linux-x64/blender
S=${MO_SRC:-n9}; for f in build/${S}_*; do cp $f build/${T}_${f#build/${S}_}; done; rm -f build/${T}_lash_preoc.*
[ -n "$MO_TEX" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python $MO_TEX $T 2>&1 | grep -E "^MO|Error|line [0-9]"
nice $BL -b build/m1.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$MOUTH5" ] && nice $BL -b build/$T.blend -P tools/mo_mouth.py -- $T $MO_ARGS 2>&1 | grep -E "^MO|Error|line [0-9]" | grep -v "$F" | cut -c1-400
[ -f build/${T}_xkeys.npz ] && nice $BL -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$JAWSUB" ] && nice $BL -b build/$T.blend -P tools/jawsub.py -- $T $JAWSUBARGS 2>&1 | grep -E "^JAWSUB|Error|line [0-9]" | cut -c1-200
nice $BL -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$MO_LOOK" ] && .venv/bin/python -c "import json,sys; p='build/$T'+'_look.json'; d=json.load(open(p)); [d.setdefault(k,{}).update(v) for k,v in json.loads(sys.argv[1]).items()]; json.dump(d,open(p,'w'),indent=1)" "$MO_LOOK"
[ "$2" == "norun" ] && exit 0
nice -n 10 .venv/bin/python metric/run15.py $T 2>&1 | grep -E "^head_" | cut -c1-250
nice -n 10 .venv/bin/python metric/run15.py $T build/${T}_expr_shots.json 2>&1 | grep -E "^head_" | cut -c1-250
