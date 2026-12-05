#!/bin/bash
# prep22_mouth.sh (r21 wave 2 MOUTH2 = prep21.sh + M22_ lines); was: prep21.sh TAG : r21 MERGED prep = prep20 + skin (neckfair21, earlobe21; NOSKIN21=1 skips) + mouth (liprim21; M21_NORIM=1 skips) + eyes (eyepiv21 sphere pivot; E21_NOPIV=1 skips)
#   -> [open mouths] tools/mouth20.py (mouth bag as a sock, x_sing / x_surprised openings warped onto the drawings; NOOM=1 skips)
#   -> [eyes] prep20_eyes.sh steps (high_front gaze = front gaze; LIDSCULPT=1 experimental; NOEYES=1 skips)
# then: ./build20.sh TAG eyes=1,0 closedcards
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp; mkdir -p $TMPDIR
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; shift
export MZ20=${MZ20:-$PWD/build/mouth20_zone_b.npz}   # frozen copy of the mouth agent's FINAL zone sets (p13: mouthzone.py n0, no grow)
rm -f build/${T}_fit_preneck.npz build/${T}_fit_prelobe21.npz build/${T}_eyepiv.npz build/${T}_xkeys_preeye.npz build/${T}_fit_premouth.npz build/${T}_xkeys_premouth.npz build/${T}_fit_prepoke.npz build/${T}_fit_prelid.npz build/${T}_mouth20.npz build/${T}_fit_prerim.npz build/${T}_xkeys_prerim.npz build/${T}_fit_prerim2.npz build/${T}_xkeys_prerim2.npz build/${T}_rim21.npz   # stale backups would be taken as the start state
./prep19.sh $T
[ -z "$NOSKIN21" ] && [ -z "$NONECKFAIR" ] && .venv/bin/python tools/neckfair21.py $T ${S21_NECKFAIR_ARGS:-cap=0.008} 2>&1 | grep -E "^NECKFAIR|Error|line [0-9]"
[ -z "$NOSKIN21" ] && [ -z "$NOLOBE" ] && .venv/bin/python tools/earlobe21.py $T ${S21_LOBE_ARGS:-mode=1 it=4 z1=0.20 z0=0.06} 2>&1 | grep -E "^EARLOBE21|Error|line [0-9]"
[ -z "$NOMOUTH" ] && .venv/bin/python tools/mouthpoke.py $T $MOUTHPOKE 2>&1 | grep -E "^MOUTHPOKE|Error|line [0-9]"
[ -z "$M21_NORIM" ] && export M21_RIM=1; [ -n "$M22_LOWLIP" ] && [ -z "$M22_NOMISSFIX" ] && export M22_MISSFIX=1   # r21 wave 2: rim rows with a ray miss collapse onto the rim
[ -n "$M21_RIM" ] && .venv/bin/python tools/liprim21.py $T $M21_RIMARGS 2>&1 | grep -E "^LIPRIM21|Error|line [0-9]"
[ -z "$NOOM" ] && .venv/bin/python tools/mouth20.py $T $OM20PREP 2>&1 | grep -E "^MOUTH20|Error|line [0-9]"
[ -z "$NOEYES" ] && NOPREP19=1 ./prep20_eyes.sh $T
export E21_PIV=$PWD/build/${T}_eyepiv.npz
[ -z "$NOEYES" ] && [ -z "$E21_NOPIV" ] && .venv/bin/python tools/eyepiv21.py $T 2>&1 | grep -E "^EYEPIV21|Error|line [0-9]"
[ -z "$NOEYES" ] && [ -z "$NOEYEKEYS" ] && .venv/bin/python tools/eyekeys20.py $T $EYEKEYS 2>&1 | grep -E "^EYEKEYS20|Error|line [0-9]"   # r20 merge: smile / sing keys keep the neutral eye (see the tool)
[ -n "$M21_RIM" ] && .venv/bin/python tools/liprim21.py $T post $M21_RIMARGS 2>&1 | grep -E "^LIPRIM21|Error|line [0-9]"
true
