#!/bin/bash
# iter.sh TAG SRC "skinclean args" : copy SRC's build files to TAG, re-run skinclean from SRC's pre-clean texture + open-mouth look/bake, re-apply, score (skips the paint steps)
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; T=$1; SRC=$2
export HAIRLOOK=$PWD/build/hair3_look_snap_h12.json HAIRBLEND=$PWD/build/hair3_snap_h12.blend NOSEUV=1 INNERDARK=1 MOUTH20=1 MOUTHFLAT=1 OM20=1 MZ20=$PWD/build/mouth20_zone_b.npz
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'; BL=~/opt/blender-4.5.17-linux-x64/blender
if [ "$T" != "$SRC" ]; then for f in build/${SRC}_*; do case $f in *.glb|*.blend|*.blend1|*_base.npz) ;; *) cp $f build/${T}_${f#build/${SRC}_};; esac; done; fi
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/skinclean.py $T again $3 hairnpz=build/n1_base.npz 2>&1 | grep -E "^SKINCLEAN.*done|Error|line [0-9]"
.venv/bin/python tools/mouth20.py $T look 2>&1 | grep -E "Error|line [0-9]"
[ -z "$NOLIPBAKE" ] && .venv/bin/python tools/mouth20_bake.py $T 2>&1 | grep -E "Error|line [0-9]"
$BL -b ../jade_r13_mh/build/jade_r13d.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|Error|line [0-9]" | grep -v "$F" | cut -c1-200
$BL -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
$BL -b build/$T.blend -P tools/mouth20_bl.py -- $T 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
$BL -b build/$T.blend -P tools/jawsub.py -- $T 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-400
$BL -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
.venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G" | cut -c1-200
