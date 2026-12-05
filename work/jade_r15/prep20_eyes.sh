#!/bin/bash
# prep20_eyes.sh TAG : r20 eyes geometry prep = prep19 [+ LIDSCULPT=1 (experimental, OFF): lid opening warped onto the drawn opening (lidfit) + socket skin moved in front of the
# eyeball outside the drawn opening / tucked behind it inside (lidcover), twice, + lidwrap]. Optional: EYEDZ/EYEDZ1 (eyepush), GAZEFIT=1 (per-view gaze re-solve from limbus circles).
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; shift
[ -z "$NOPREP19" ] && ./prep19.sh $T
g() { flock /tmp/vibesong-gpu.lock .venv/bin/python tools/$1.py $T 2>&1 | grep -E "^LIDFIT final|^LIDCOVER|^GAZEFIT|^LIDWRAP|^EYEPUSH|Error|line [0-9]" | cut -c1-240; }
cp build/${T}_fit.npz build/${T}_fit_prelid.npz
[ -n "$EYEDZ$EYEDZ1" ] && g eyepush   # off by default: moving an eyeball needs a per-eye gaze re-solve
if [ -n "$LIDSCULPT" ]; then LIDITERS=2 g lidfit; g lidcover; LIDITERS=2 g lidfit; g lidcover; g lidwrap; fi
[ -n "$GAZEFIT" ] && g gazefit
# the fit's high_front gaze is a wild value (pitch 59 deg) that only worked with lashes baked on the eyeball: use the front gaze
[ -z "$KEEPHFGAZE" ] && .venv/bin/python -c "import numpy as np; p='build/${T}_fit.npz'; st=dict(np.load(p)); st['gaze_head_high_front']=st['gaze_head_front'].copy(); np.savez(p, **st)"
true
