#!/bin/bash
# r5/lp/tail.sh TAG [norun] : lp (lips) branch fast loop on the lead's merge M2 (copy of r5/mo/tail.sh, MO_SRC default M2). Needs: source r5/merge/env.sh.
#   Copies build/M2_* to TAG, [LPOC: tools/lp_opencard.py re-cuts the open-mouth card alpha] -> apply_fit -> [LIP5: tools/lp_bagsnap.py $LP_SNAP] -> [MOUTH5 mo_mouth] -> add_xkeys -> jawsub
#   -> export_base -> run15 neutral + expressions (n9's solved expression shots).
cd /home/jade/Documents/vibesong/work/max_r1; source ./r4env.sh; T=$1; export TMPDIR=$PWD/tmp HAIRBLEND=${HAIRBLEND:-$PWD/hair2/hair.blend} HAIRLOOK=${HAIRLOOK:-$PWD/hair2/look.json}
F='handlers\|faceit\|arp_\|uvpack'; BL=~/opt/blender-4.5.17-linux-x64/blender
S=${MO_SRC:-M2}; for f in build/${S}_*; do cp $f build/${T}_${f#build/${S}_}; done; cp build/n9_expr_shots.json build/${T}_expr_shots.json
[ -n "$LPOC$LPOCG$LPSL" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/lp_opencard.py $T 2>&1 | grep -E "^MO|^LP|Error|line [0-9]"
[ -n "$LIP5" ] && [ -n "$LPSW" ] && nice .venv/bin/python tools/lp_swatch.py $T 2>&1 | grep -E "^LP|Error|line [0-9]"
nice $BL -b build/m1.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$LIP5" ] && nice $BL -b build/$T.blend -P tools/lp_bagsnap.py -- $T $LP_SNAP 2>&1 | grep -E "^LP|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$MOUTH5" ] && nice $BL -b build/$T.blend -P tools/mo_mouth.py -- $T $MO_ARGS 2>&1 | grep -E "^MO|Error|line [0-9]" | grep -v "$F" | cut -c1-400
[ -f build/${T}_xkeys.npz ] && nice $BL -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$JAWSUB" ] && nice $BL -b build/$T.blend -P tools/jawsub.py -- $T $JAWSUBARGS 2>&1 | grep -E "^JAWSUB|Error|line [0-9]" | cut -c1-200
nice $BL -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ "$2" == "norun" ] && exit 0
nice -n 10 .venv/bin/python metric/run15.py $T 2>&1 | grep -E "^head_" | cut -c1-250
nice -n 10 .venv/bin/python metric/run15.py $T build/${T}_expr_shots.json 2>&1 | grep -E "^head_" | cut -c1-250
