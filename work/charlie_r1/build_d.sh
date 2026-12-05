#!/bin/bash
# Opus interim 2 2026-12-05: build_d.sh = build_c.sh + SEAL2 env (tools/lipseal2.py args, Jade r20 lip seal) + POST2 env (extra POSTPAINT cmd). Was: build_c.sh T [FROM=c6] : the best-recipe build (c22 = Opus best at writing) as one command, on top of
# build_b.sh (eye stage + closed-eye blink cards + expressions). FROM must carry: lidfit'd geometry, solved per-view gaze, xkeys
# (c6 does: c4 lidfit -> c5 fit_xkeys -> c6 clean_eye + gaze_solve). Steps:
#  PREFIT  : clean eyeball texture from the fitted one (FROM_etex_prefit.png = the photo-fit eyeball) + unlit skin band past ~75 deg (hides
#            eyeball poke-through at the outer lid corner in 3/4).
#  PREPAINT: median de-speckle of the skin (full-res fit checker), bilateral on the neck rows; multi-view region repaint from the drawings
#            (nose, mouth corners, jaw, bridge from front+3/4; face2 = rest of the 3/4-facing skin minus eyes/brows/hair masks).
#            NECK=1 adds the neck region paint (c23 test).
#  eye     : EYEREACH_Q34=999 -> the 3/4 eye cards are opaque over the opening (drawn eye, view-gated by the lash shader's tent fade).
#  POSTPAINT: inpaint the eyepaint speck under the right eye, eyebag/inner swatches to skin-shadow / softer brown, flat seam colour on
#            the inner-lip rim (white glint), teeth 6 mm back.
set -eu
cd "$(dirname "$0")"
T=$1; FROM=${2:-c6}; export T
PP=".venv/bin/python tools/skin_smooth.py $T passes=0 > log/${T}_smooth.log 2>&1 && .venv/bin/python tools/skin_smooth.py $T passes=2 ymin=0.58 >> log/${T}_smooth.log 2>&1"
for r in nose mouthc jaw bridge; do PP="$PP && ./gpu.sh .venv/bin/python tools/mvpaint.py $T $r views=head_front,head_q34_l,head_q34_r > log/${T}_mv_$r.log 2>&1"; done
PP="$PP && ./gpu.sh .venv/bin/python tools/mvpaint.py $T face2 views=head_q34_l,head_q34_r fdil=15 > log/${T}_mv_face.log 2>&1"
[ -z "${NECK:-}" ] || PP="$PP && ./gpu.sh .venv/bin/python tools/mvpaint.py $T neck views=head_front,head_q34_l,head_q34_r > log/${T}_mv_neck.log 2>&1"
POST=".venv/bin/python tools/tex_fix.py $T 1734,1321,29,40 > log/${T}_texfix.log 2>&1 && .venv/bin/python tools/swatch.py $T eyebag=95,128,186 inner=${INNER:-44,58,104} > log/${T}_swatch.log 2>&1 && .venv/bin/python tools/lipring.py $T col=${LIPCOL:-70,95,170} w=14 > log/${T}_lip.log 2>&1"
[ -z "${BROW:-}" ] || POST="$POST && .venv/bin/python tools/browfix.py $T $BROW > log/${T}_brow.log 2>&1"
[ -z "${POST2:-}" ] || POST="$POST && $POST2"
PF="cp build/${FROM}_etex_prefit.png build/${T}_etex.png && .venv/bin/python tools/clean_eye.py $T skin=115,158,226 > log/${T}_clean.log 2>&1"
[ -z "${SEAL2:-}" ] || PF="$PF && .venv/bin/python tools/lipseal2.py $T $SEAL2 > log/${T}_seal2.log 2>&1"
[ -z "${LIPSEAL:-}" ] || PF="$PF && .venv/bin/python tools/lipseal.py $T $LIPSEAL > log/${T}_lipseal.log 2>&1"
TEETHBACK=${TEETHBACK:-0.006} EYEREACH_Q34=999 PREFIT="$PF" PREPAINT="$PP" POSTPAINT="$POST" ./build_b.sh "$T" "$FROM"
