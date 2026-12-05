#!/bin/bash
# prep22.sh TAG : r21 FINAL MERGE prep = prep21.sh + wave two: ear S22_HANG (earhang22), eyes E21_LID/E21_MIRZ/E22_MEMB (lid sculpt + membrane); all env-gated, unset = prep21 exactly
#   -> [open mouths] tools/mouth20.py (mouth bag as a sock, x_sing / x_surprised openings warped onto the drawings; NOOM=1 skips)
#   -> [eyes] prep20_eyes.sh steps (high_front gaze = front gaze; LIDSCULPT=1 experimental; NOEYES=1 skips)
# then: ./build20.sh TAG eyes=1,0 closedcards
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp; mkdir -p $TMPDIR
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; shift
export MZ20=${MZ20:-$PWD/build/mouth20_zone_b.npz}   # frozen copy of the mouth agent's FINAL zone sets (p13: mouthzone.py n0, no grow)
rm -f build/${T}_fit_preliptip26.npz build/${T}_fit_prejawout26.npz build/${T}_fit_prejawneck25.npz build/${T}_fit_prenosefair23.npz build/${T}_fit_prelid21.npz build/${T}_fit_prememb.npz build/${T}_fit_prehang22.npz build/${T}_fit_preneck.npz build/${T}_fit_prelobe21.npz build/${T}_eyepiv.npz build/${T}_xkeys_preeye.npz build/${T}_fit_premouth.npz build/${T}_xkeys_premouth.npz build/${T}_fit_prepoke.npz build/${T}_fit_prelid.npz build/${T}_mouth20.npz build/${T}_fit_prerim.npz build/${T}_xkeys_prerim.npz build/${T}_fit_prerim2.npz build/${T}_xkeys_prerim2.npz build/${T}_rim21.npz   # stale backups would be taken as the start state
./prep19.sh $T
[ -z "$NOSKIN21" ] && [ -z "$NONECKFAIR" ] && .venv/bin/python tools/neckfair21.py $T ${S21_NECKFAIR_ARGS:-cap=0.008} 2>&1 | grep -E "^NECKFAIR|Error|line [0-9]"
[ -n "$J25_JAWNECK" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/jawneck25.py $T ${J25_JAWNECK_ARGS:-alpha=0.1 cap=0.003} 2>&1 | grep -E "^JAWNECK25|Error|line [0-9]" | cut -c1-220   # r23 pjaw: low-pass fairing of the under-jaw / neck-side ridges (after neckfair21, before profsil); unset = q4
[ -n "$J25_PROFSIL" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/profsil.py $T iters=${J25_PROFSIL_IT:-4} 2>&1 | grep -E "PROFSIL iter|Error|line [0-9]" | cut -c1-200   # r23 pjaw: chin / under-chin / neck-front midline back onto the drawn PROFILE outlines after the r21 neck fairing (which dropped the under-chin 2-4 mm); unset = q4
[ -z "$NOSKIN21" ] && [ -z "$NOLOBE" ] && .venv/bin/python tools/earlobe21.py $T ${S21_LOBE_ARGS:-mode=1 it=4 z1=0.20 z0=0.06} 2>&1 | grep -E "^EARLOBE21|Error|line [0-9]"
[ -n "$S22_HANG" ] && .venv/bin/python tools/earhang22.py $T $S22_HANG_ARGS 2>&1 | grep -E "^EARHANG22|Error|line [0-9]"   # r21 ear: hanging lobe (front-plane field)
[ -z "$NOMOUTH" ] && .venv/bin/python tools/mouthpoke.py $T $MOUTHPOKE 2>&1 | grep -E "^MOUTHPOKE|Error|line [0-9]"
[ -z "$M21_NORIM" ] && export M21_RIM=1; [ -z "$M22_OFF" ] && [ -z "$M22_NOMISSFIX" ] && export M22_MISSFIX=1   # r21 wave 2 mouth: rim rows with a ray miss collapse onto the rim (M22_OFF=1 = prep21)
[ -n "$M21_RIM" ] && .venv/bin/python tools/liprim21.py $T $M21_RIMARGS 2>&1 | grep -E "^LIPRIM21|Error|line [0-9]"
[ -z "$NOOM" ] && .venv/bin/python tools/mouth20.py $T $OM20PREP 2>&1 | grep -E "^MOUTH20|Error|line [0-9]"
[ -z "$NOEYES" ] && NOPREP19=1 ./prep20_eyes.sh $T
export E21_PIV=$PWD/build/${T}_eyepiv.npz
[ -z "$NOEYES" ] && [ -n "$E21_MIRZ" ] && .venv/bin/python tools/lidmirror21.py $T 2>&1 | grep -E "^LIDMIRROR21|Error|line [0-9]"
[ -z "$NOEYES" ] && [ -z "$E21_NOPIV" ] && .venv/bin/python tools/eyepiv21.py $T 2>&1 | grep -E "^EYEPIV21|Error|line [0-9]"
[ -z "$NOEYES" ] && [ -n "$E24_CAP" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/eyecap24.py $T $E24_CAP_ARGS 2>&1 | grep -E "^EYECAP24 $T|^EYECAP24 tilt|Error|line [0-9]" | cut -c1-240   # r23 eyes: tilted iris plane in the eyeball (dcap in T_eyepiv.npz) + 3/4 gazes on the drawn limbus; unset = n5
g21() { flock /tmp/vibesong-gpu.lock .venv/bin/python tools/$1.py $T $2 2>&1 | grep -E "^LIDFIT final|^LIDCOVER|^LIDWRAP|^LID21|^LIDMEMB|Error|line [0-9]" | cut -c1-240; }
if [ -n "$E21_LID" ]; then cp build/${T}_fit.npz build/${T}_fit_prelid21.npz; for i in $(seq ${E21_LIDROUNDS:-2}); do [ -z "$E21_NOLIDFIT" ] && LIDITERS=2 g21 lidfit; g21 lidcover; done; [ -z "$E22_NOWRAP" ] && g21 lidwrap; [ -n "$E22_MEMB" ] && g21 lidmemb22 "$E22_MEMB_ARGS"; fi
[ -z "$NOEYES" ] && [ -z "$NOEYEKEYS" ] && .venv/bin/python tools/eyekeys20.py $T $EYEKEYS 2>&1 | grep -E "^EYEKEYS20|Error|line [0-9]"   # r20 merge: smile / sing keys keep the neutral eye (see the tool)
[ -n "$M21_RIM" ] && .venv/bin/python tools/liprim21.py $T post $M21_RIMARGS 2>&1 | grep -E "^LIPRIM21|Error|line [0-9]"
true
[ -n "$N23_FAIR" ] && .venv/bin/python tools/nosefair23.py $T ${N23_FAIR_ARGS:-cap=0.004 pits=0.003} 2>&1 | grep -E "^NOSEFAIR23 [a-z]+[0-9]|Error|line [0-9]"   # r22 nose: philtrum trench faired (LAST prep step; expression keys are deltas); unset = prep22
[ -n "$N26_JAWOUT" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/jawout26.py $T ${N26_JAWOUT_ARGS:-rounds=2 cap=1.5} 2>&1 | grep -E "^JAWOUT26|Error|line [0-9]" | cut -c1-220   # r23 nose3: 3/4 far-side jaw outline onto the drawn skin edge, in PREP (skin2 jawfit as a late step slid the paint); at the END of prep (after nosefair23): right after profsil Vb still holds the un-warped mouth bag / pre-liprim lips, which fall into the outline band (ta1: chin V); unset = q8
[ -n "$N26_LIPTIP" ] && flock /tmp/vibesong-gpu.lock .venv/bin/python tools/liptip26.py $T ${N26_LIPTIP_ARGS:-gain=0.8 cap=1.5} 2>&1 | grep -E "^LIPTIP26 $T|Error|line [0-9]" | cut -c1-220   # r23 nose3: upper-lip profile (fuller above, tubercle tip back; midline z only, both profiles must agree); LAST prep step, after nosefair23 (measured on the final prep shape: mouthpoke / liprim21 / nosefair23 move the lip profile; expression keys are deltas); unset = q8
true
