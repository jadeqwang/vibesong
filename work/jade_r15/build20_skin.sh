#!/bin/bash
# r20 skin agent copy of build19.sh (+ tools/skinclean.py before apply_fit; NOSKINCLEAN=1 = build19). r19 build: NOEAR=1 ./prep18.sh TAG && .venv/bin/python tools/sculpt19.py TAG && HAIRLOOK=$PWD/build/hair3_look_snap_g20.json HAIRBLEND=$PWD/build/hair3_snap_g20.blend ./build19.sh TAG eyes=1,0 closedcards
# = build17 + eyebake19 (clean sphere eyeball, lid-shadow layer, gaze re-solve) after export_fit; optional steps appear below as they are adopted
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp; mkdir -p $TMPDIR   # r20: /tmp tmpfs is full, scratch on disk
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; shift
export HAIRLOOK=${HAIRLOOK:-$PWD/build/hair3_look_snap_g20.json} HAIRBLEND=${HAIRBLEND:-$PWD/build/hair3_snap_g20.blend}   # current hair snapshot (round 5, f13)
export NOSEUV=1   # r19: nose-base uv island (fitlib.new_uvs), painted by tools/nosepaint.py
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/export_fit.py $T 2>&1 | grep -E "^EXPORT|Error|line [0-9]"
[ -n "$EYEBAKE" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/eyebake19.py $T 2>&1 | grep -E "^EYEBAKE|Error|line [0-9]"
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/eyepaint.py $T fresh "$@" 2>&1 | grep -E "^EYEPAINT|Error|line [0-9]"
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/viewpaint.py $T 2>&1 | grep -E "^VIEWPAINT neck|Error|line [0-9]"
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/sidecard.py $T 2>&1 | grep -E "^SIDECARD|Error|line [0-9]"
[ -z "$NOTONE" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/tonefix.py $T $TONEARGS 2>&1 | grep -E "^TONEFIX|Error|line [0-9]"   # r19 skin agent: tone field, de-dither, grain + edge shade look keys
[ -f tools/nosepaint.py ] && [ -z "$NONOSE" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/nosepaint.py $T 2>&1 | grep -E "^NOSEPAINT|Error|line [0-9]"
[ -z "$NOSKINCLEAN" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/skinclean.py $T $SKINCLEAN 2>&1 | grep -E "^SKINCLEAN|Error|line [0-9]"   # r20 skin agent: hair shadow / strands out of the skin texture, neck + under-jaw field, chin seam lines (SKINCLEAN="do=hair,neck,lines k=v ..")
~/opt/blender-4.5.17-linux-x64/blender -b ../jade_r13_mh/build/jade_r13d.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|^LASH|Error|line [0-9]" | grep -v "$F" | cut -c1-400
[ -f build/${T}_xkeys.npz ] && ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -z "$NOJAWSUB" ] && ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/jawsub.py -- $T $JAWSUB 2>&1 | grep -E "^JAWSUB|Error|line [0-9]" | grep -v "$F" | cut -c1-400   # r19 jaw agent: jaw/chin/ear outline subdivision
~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
if [ -f tools/nosepaint.py ] && [ -z "$NONOSE" ] && [ -n "$NOSELOOP" ]; then   # r19 closed loop: render once, correct the nose-base albedo by drawing/render, re-apply (x2)
for it in 1 2; do
.venv/bin/python metric/run15.py $T > /dev/null 2>&1
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/nosepaint.py $T fix 2>&1 | grep -E "^NOSEPAINT|Error|line [0-9]"
~/opt/blender-4.5.17-linux-x64/blender -b ../jade_r13_mh/build/jade_r13d.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|^LASH|Error|line [0-9]" | grep -v "$F" | cut -c1-400
[ -f build/${T}_xkeys.npz ] && ~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
~/opt/blender-4.5.17-linux-x64/blender -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
done
fi
.venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G"
