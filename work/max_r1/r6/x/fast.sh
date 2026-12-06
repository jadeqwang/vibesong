#!/bin/bash
# r6/x/fast.sh TAG (r6 x ear fork copy of r5/merge/fast.sh: + EARX6 line, mbuild -> r6/x/mbuild.sh)
# r5/merge/fast.sh TAG (lead merge: nz fast path + mo lines; env from r5/merge/env.sh) [FROM=n9] : nz branch fast build = n9 recipe from FROM's post-GEO fit state (r4base env: r2base + r3base + r4env), via r5/nz/mbuild.sh.
# NOSE5=1 turns on the nose branch: NOSE5FAIR (fair args, geometry, on the copied fit) / NOSE5UV (frozen alar island file) / nz_nosepaint (NOSE5PAINT args). Unset = n9 recipe.
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; FR=${2:-n9}
export EYEHOLEERODE=4 LIDYMAX=0.006 LIDNEAR=0.06 NOCLEAN=1 EYEHOLE=mp EYEAUTH=1 IRISSCALE=1.0 IRISGAIN=1.0 SCLGAIN=1.0 EYEDZ=-0.002 EYEREACH=5 CARDVIEWS=head_front,head_q34_l,head_q34_r
export CLOSEDCARDS=1 HAIRBLEND=$PWD/hair2/hair.blend HAIRLOOK=$PWD/hair2/look.json UNFOLDR=0.035 TMPDIR=$PWD/tmp FEAT=1 DEDITHER=dsig=1.5
source ./r4env.sh; [ -z "$NOOLDCLEAN" ] && export JAWPAINTARGS="border=0.35 oldclean=1"
for f in fit.npz tex.png etex.png vis.npz unfold.npy; do cp build/${FR}_$f build/${T}_$f; done; rm -f build/${T}_fit_prenz.npz build/${T}_fit_prenzunf.npz build/${T}_tex_final_prenz.png
[ -n "$EAR5" ] && [ -n "$ER_UJ" ] && flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/unfoldjaw.py $T 2>&1 | grep UNFOLD   # r5 er: unfold the folded tris behind the jaw angle (appends to TAG_unfold.npy -> texfill)
[ -n "$EARX5" ] && nice .venv/bin/python tools/ex_earlobe.py $T $T $EXLOBE_ARGS 2>&1 | grep -E "^EXLOBE|Error|line [0-9]"   # r5 ex: lobe lift (smooth field) on the copied fit
[ -n "$EARX6" ] && nice .venv/bin/python tools/x6_earmove.py $T $T $EARX6_ARGS 2>&1 | grep -E "^X6EAR|Error|line [0-9]"   # r6 x: ear moved back onto the drawn profile ear (skin slides)
if [ -n "$NOSE5" ]; then
  export NOSE5UV=${NOSE5UV:-$PWD/build/nz_alar.npz}
  [ -n "$NOSE5UNF" ] && cp build/${T}_fit.npz build/${T}_fit_prenzunf.npz
  [ -n "$NOSE5UNF" ] && UNFOLDVIEWS=head_front,head_q34_l,head_q34_r,head_profile_l,head_profile_r,head_q34_high,head_q34_low flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python tools/nz_unfold.py $T $NOSE5UNF 2>&1 | grep -E "^NZUNFOLD|Error|line [0-9]"
  [ -n "$NOSE5FAIR" ] && nice .venv/bin/python tools/nz_nosefair.py $T $NOSE5FAIR 2>&1 | grep -E "^NZFAIR|Error|line [0-9]"
fi
./r6/x/mbuild.sh $T $T "views=head_front,head_q34_l,head_q34_r,head_profile_l,head_profile_r face=1 noneck=1 noears=1 lo3=0.30 hi3=0.55 protect=1 xmax=0.075"
