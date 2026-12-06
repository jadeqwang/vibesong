#!/bin/bash
#   + eyes   (NOEYES=1 off): tools/eyeauth20.py (clean eyeball, SKINOUT) + tools/eyepaint20.py (per-view eye cards front + both 3/4)
#   + mouth  (NOMOUTH=1 off): MOUTH20=1 muzzle uv island / interior swatch / seam match (fitlib.new_uvs, nosepaint), zone sets $MZ20
#   + open mouths (NOOM=1 off): OM20=1 cavity swatch ramp, [NOLIPBAKE=1 off] inner-lip bake, teeth + tongue placement (mouth20_bl)
#   + skin   (NOSKINCLEAN=1 off): tools/skinclean.py $SKINCLEAN (default do=neck,lines; do=hair,neck,lines = hair shadow out of the skin)
#   + INNERDARK=1: export_fit paints the mouth-bag swatch dark again (commented out by accident since r19)
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp; mkdir -p $TMPDIR
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; shift
export HAIRLOOK=${HAIRLOOK:-$PWD/build/hair3_look_snap_h12.json} HAIRBLEND=${HAIRBLEND:-$PWD/build/hair3_snap_h12.blend}
export NOSEUV=1 INNERDARK=1 MZ20=${MZ20:-$PWD/build/mouth20_zone_b.npz}
[ -z "$NOMOUTH" ] && export MOUTH20=1 MOUTHFLAT=1
[ -z "$NOOM" ] && export OM20=1
if [ -z "$NOEYES" ]; then export EYEHOLE=${EYEHOLE:-mp} EYEHOLEERODE=${EYEHOLEERODE:-4} EYEREACH=${EYEREACH:-5} SKINOUT=${SKINOUT:-1} CARDVIEWS=${CARDVIEWS:-head_front,head_q34_l,head_q34_r}; fi
export E21_PIV=$PWD/build/${T}_eyepiv.npz HOLEGROW=${HOLEGROW:-0} SKINGROW=${SKINGROW:-8}; [ -z "$NOBROW21" ] && export E21_BROWGAIN=${E21_BROWGAIN:-0.9} E21_BROWSIG=${E21_BROWSIG:-0.6}
rm -f build/${T}_neckmask.png
SKINCLEAN=${SKINCLEAN:-do=hair,neck,lines neckgate=0.3 neckkeep=1 neckshc=0.5 neckamt=0.8 neckyaw0=8 neckyaw1=32}; SKCNPZ=${SKCNPZ:-build/n1_base.npz}
F='handlers\|faceit\|arp_\|uvpack'; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
[ -n "$N23" ] && export N23_ALARUV=${N23_ALARUV:-$PWD/build/alar23_zone.npz}   # r22 nose: alar-crease uv islands (frozen zone file, tools/alarzone23.py); unset = m5
[ -z "$M21_NORIMUV" ] && [ -f build/${T}_rim21.npz ] && export M21_RIMUV=$PWD/build/${T}_rim21.npz M21_GUMUV=1 NOLIPBAKE=1   # r21 mouth: rim grid uv island + gum on the swatch ramp; the r20 lip bake is replaced by lippaint21
[ -n "$M23_LIB" ] && OM20BL="$OM20BL lib=$M23_LIB $M23_LIB_ARGS"   # r22 open mouths: CC0 library teeth / gums / tongue (tools/mouth23_lib.py)
[ -n "$O24" ] && [ -n "$M23_LIB" ] && OM20BL="$OM20BL $O24_BL"   # r23 open mouths: per-key teeth show (osurp) + tongue tilt override (later args win in mouth20_bl)
[ -z "$M21_NOTEETH" ] && export M21_MOUTHLOOK=1 && OM20BL="tflat=1 tgap=1.12 tround=1 lscale=0.5 lback=0.021 $OM20BL"   # r21 mouth: even tooth band, rounded tongue, whiter teeth / pinker tongue look
BL=~/opt/blender-4.5.17-linux-x64/blender; L="flock /tmp/vibesong-gpu.lock"
$L .venv/bin/python tools/export_fit.py $T 2>&1 | grep -E "^EXPORT|Error|line [0-9]"
[ -n "$SKINFIRST" ] && [ -z "$NOSKINCLEAN" ] && $L .venv/bin/python tools/skinclean.py $T $SKINFIRST hairnpz=$SKCNPZ 2>&1 | grep -E "^SKINCLEAN|Error|line [0-9]"   # order B test: hair cleanup BEFORE the eye paint
if [ -z "$NOEYES" ]; then
$L .venv/bin/python tools/${EYEAUTHTOOL:-eyeauth20}.py $T 2>&1 | grep -E "^EYEAUTH.*done|Error|line [0-9]"
$L .venv/bin/python tools/eyepaint20.py $T fresh "$@" 2>&1 | grep -E "^EYEPAINT|Error|line [0-9]"
else
$L .venv/bin/python tools/eyepaint.py $T fresh "$@" 2>&1 | grep -E "^EYEPAINT|Error|line [0-9]"
fi
$L .venv/bin/python tools/viewpaint.py $T 2>&1 | grep -E "^VIEWPAINT neck|Error|line [0-9]"
$L .venv/bin/python tools/sidecard.py $T 2>&1 | grep -E "^SIDECARD.*total|Error|line [0-9]"
[ -z "$NOTONE" ] && $L .venv/bin/python tools/tonefix.py $T $TONEARGS 2>&1 | grep -E "^TONEFIX.*done|Error|line [0-9]" | cut -c1-80
[ -z "$NONOSE" ] && $L .venv/bin/python tools/nosepaint.py $T 2>&1 | grep -E "^NOSEPAINT|Error|line [0-9]"
[ -z "$NOSKINCLEAN" ] && $L .venv/bin/python tools/skinclean.py $T $SKINCLEAN hairnpz=$SKCNPZ 2>&1 | grep -E "^SKINCLEAN|Error|line [0-9]"
[ -z "$M22_OFF" ] && rm -f build/${T}_tex_final_prelip.png && [ -z "$M22_ITER" ] && rm -f build/${T}_tex_final_prelip22.png   # stale backups would be taken as the start state
[ -z "$M22_OFF" ] && $L .venv/bin/python tools/lippaint22.py $T ${M22_LOWLIP_ARGS:-blend=1 cy=1.403 rx=0.036 ry=0.024 in=0.65 ytop=9} 2>&1 | grep -E "^LIPPAINT22 [a-z]+[0-9]|LIPPAINT22 tone|Error|line [0-9]"   # r21 wave 2: lower lip / mentolabial texels re-projected (V under the lower lip)
[ -z "$M21_NOLIPPAINT" ] && [ -f build/${T}_rim21.npz ] && $L .venv/bin/python tools/$([ -n "$M25_LIP" ] && echo lippaint25 || ([ -n "$M24_LIPBLEND" ] && echo lippaint24 || echo lippaint21)).py $T $M21_LIPPAINT $M24_LIPBLEND_ARGS $M25_LIP_ARGS 2>&1 | grep -E "^LIPPAINT2[145]|Error|line [0-9]"   # r21 mouth: rim texels repainted on the rebuilt rim
[ -n "$M23_RIMCLEAN" ] && .venv/bin/python tools/rimclean23.py $T $M23_RIMCLEAN_ARGS 2>&1 | grep -E "^RIMCLEAN23|Error|line [0-9]"   # r22 open mouths: corner columns of the rim grid island cleaned + 4 px gutter (after lippaint21)
rm -f build/${T}_tex_final_prenose23.png; [ -n "$N23" ] && $L .venv/bin/python tools/nosepaint23.py $T ${N23_PAINT_ARGS:-ucx=0.0125 frontw=2} 2>&1 | grep -E "^NOSEPAINT23 [a-z]+[0-9]|Error|line [0-9]"   # r22 nose: alar islands painted whole + neighbours / philtrum blended (after lippaint21, before earpaint22 / neckalpha21)
[ -n "$OM20" ] && .venv/bin/python tools/mouth20.py $T look $OM20LOOK 2>&1 | grep -E "^MOUTH20|Error|line [0-9]"
[ -n "$OM20" ] && [ -z "$NOLIPBAKE" ] && .venv/bin/python tools/mouth20_bake.py $T $LIPBAKE 2>&1 | grep -E "^MOUTH20BAKE|Error|line [0-9]"
[ -z "$S22_NOEARPAINT" ] && [ -f ${S22_EARGAIN:-build/ear22_gain.npz} ] && .venv/bin/python tools/earpaint22.py apply $T $S22_EARPAINT_ARGS 2>&1 | grep -E "^EARPAINT22|Error|line [0-9]"   # r21 ear: drawn low-frequency tone on the ear (frozen gain file)
[ -n "$S23_TRAGUS" ] && $L .venv/bin/python tools/tragus23.py $T $S23_TRAGUS_ARGS 2>&1 | grep -E "^TRAGUS23|Error|line [0-9]"   # r22 skin: yellow chroma outliers on the ear island (tragus streak); after earpaint22
[ -n "$S23_NECK" ] && [ -f build/${T}_neckmask.png ] && .venv/bin/python tools/neckpaint23.py apply $T $S23_NECK_ARGS 2>&1 | grep -E "^NECKPAINT23|Error|line [0-9]"   # r22 skin: drawn neck tone -> shader mask (+ front albedo); frozen file S23_NECKMASK
[ -n "$S24_NECKALB" ] && [ -n "$S23_NECK" ] && .venv/bin/python tools/neckalb24.py $T $S24_NECKALB 2>&1 | grep -E "^NECKALB24|Error|line [0-9]"   # r23 skin: neck albedo share 0.5 + S24_NECKALB of the frozen r22 gain (right after neckpaint23, before neckalpha21); unset = n5
rm -f build/${T}_tex_final_prenfill25.png; [ -n "$K25_NFILL" ] && $L .venv/bin/python tools/nfill25.py $T $K25_NFILL_ARGS 2>&1 | grep -E "^NFILL25|Error|line [0-9]"   # r23 nfill (rn4): hair-residue outliers on the newly exposed neck / cheek-side texels + frozen neck-side tone gain; after neckalb24, before iriswarp23 / neckalpha21; unset = q8
rm -f build/${T}_tex_final_prenside27.png; [ -n "$K27_NSIDE" ] && $L .venv/bin/python tools/nside27.py $T $K27_NSIDE_ARGS 2>&1 | grep -E "^NSIDE27|Error|line [0-9]"   # r24 neck (uc10): side texels no drawing shows as skin (drawn hair there; grazing front / 3/4 paint; ghost lobe under the ear) -> smooth clean field; after nfill25, before iriswarp23 / neckalpha21; unset = u1
[ -n "$W27_TEMPLE" ] && rm -f build/${T}_tex_final_pretemple27.png && $L .venv/bin/python tools/temple27.py $T $W27_TEMPLE_ARGS 2>&1 | grep -E "^TEMPLE27|Error|line [0-9]" | cut -c1-300   # r24 temple (ug7): hair baked into the skin beside the outer eye corners (second brow-tail stroke, lash-wing smear, hair-shadow fan, stair-stepped borders) -> smooth field of its own clean skin; after nside27, before earpaint27 / iriswarp23 / neckalpha21; unset = u3
[ -n "$E23_WARP" ] && $L .venv/bin/python tools/iriswarp23.py $T ${E23_WARP_ARGS:-grow=1.12} 2>&1 | grep -E "^IRISWARP23|Error|line [0-9]" | cut -c1-200   # r22 eyes: view-dependent iris warp (eyeball shows the drawn 3/4 limbus ellipse; look keys painteye.*; use with E23_IRISCARD=q34)
[ -n "$R27_EARPAINT" ] && .venv/bin/python tools/earpaint27.py apply $T $R27_EARPAINT_ARGS 2>&1 | grep -E "^EARPAINT27|Error|line [0-9]" | cut -c1-300   # r24 ear: clean ear albedo, old front / 3/4 look into the view-gated mask (right BEFORE neckalpha21); unset = q10b
[ -n "$R29_EARMASK" ] && .venv/bin/python tools/earmask29.py apply $T 2>&1 | grep -E "^EARMASK29|Error|line [0-9]" | cut -c1-300   # r26 ear: frozen front / 3/4 ear mask solved against the drawings (replaces the old-paint ratio earpaint27 just wrote on the ear islands); right AFTER earpaint27, BEFORE neckalpha21; unset = r25d
[ -n "$R29_EARROOT" ] && .venv/bin/python tools/earroot29.py apply $T $R29_EARROOT_ARGS 2>&1 | grep -E "^EARROOT29|Error|line [0-9]" | cut -c1-300   # r26 ear2: ear-root strips (orange / black lines in albedo + mask) inpainted from the surrounding skin; after earmask29, before neckalpha21
[ -f build/${T}_neckmask.png ] && .venv/bin/python tools/neckalpha21.py $T 2>&1 | grep -E "^NECKALPHA|Error|line [0-9]"   # r21 skin: neck mask -> texture alpha; must stay the LAST texture step
$BL -b ../jade_r13_mh/build/jade_r13d.blend -P tools/apply_fit.py -- $T 2>&1 | grep -E "^APPLIED|^LASH|Error|line [0-9]" | grep -v "$F" | cut -c1-400
[ -f build/${T}_xkeys.npz ] && $BL -b build/$T.blend -P tools/add_xkeys.py -- $T 2>&1 | grep -E "^XKEYS|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -n "$OM20" ] && $BL -b build/$T.blend -P tools/mouth20_bl.py -- $T $OM20BL 2>&1 | grep -E "^MOUTH20BL|Error|line [0-9]" | grep -v "$F" | cut -c1-300
[ -z "$NOJAWSUB" ] && $BL -b build/$T.blend -P tools/jawsub.py -- $T $JAWSUB 2>&1 | grep -E "^JAWSUB exported|Error|line [0-9]" | grep -v "$F" | cut -c1-400
[ -n "$M23_LIPSUB" ] && $BL -b build/$T.blend -P tools/lipsub23.py -- $T $M23_LIPSUB_ARGS 2>&1 | grep -E "^LIPSUB23|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r22 open mouths: lip rim strips subdivided, curved in the open keys
[ -n "$S25_LOBE" ] && $BL -b build/$T.blend -P tools/lobe25.py -- $T $S25_LOBE 2>&1 | grep -E "^LOBE25|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r23 skin2: frozen lobe-web displacement (rounded lobe; position-matched, all keys); after lipsub23, BEFORE sock24 / normsmooth24 / export_base; unset = q4
[ -n "$R27_EAR" ] && $BL -b build/$T.blend -P tools/ear25.py -- $T $R27_EAR noexport=1 2>&1 | grep -E "^EAR25|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r24 ear: frozen inward-only relief (tools/earlib27_fit.py), position-matched, all keys; after lobe25, BEFORE sock24 / normsmooth24; unset = q10b
[ -n "$O24" ] && $BL -b build/$T.blend -P tools/sock24.py -- $T $O24_ARGS 2>&1 | grep -E "^SOCK24|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r23 open mouths: constant bag normal (smooth cavity), per-tooth uv.y (separations), upper-lip mask colour attribute (pose tone); after lipsub23, before export_base
[ -n "$O26" ] && [ -n "$O24" ] && $BL -b build/$T.blend -P tools/open26.py -- $T $O26_ARGS 2>&1 | grep -E "^OPEN26|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r23 open3: inner-rim mask in COLOR.b (soft cavity edge), teeth raise, tongue widening; after sock24, before look24; unset = q8
[ -n "$M27" ] && [ -n "$O26" ] && $BL -b build/$T.blend -P tools/open27.py -- $T $M27_ARGS 2>&1 | grep -E "^OPEN27|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r24 mouth: tongue reshaped in the open keys; after open26, before the look lines / pjtone / normsmooth24; unset = q10b
[ -n "$M29" ] && $BL -b build/$T.blend -P tools/open29_relax.py -- $T $M29_ARGS 2>&1 | grep -E "^OPEN29RELAX|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r26 mouth: corner relax of the open keys (rolled fold under the commissure band); after open27
[ -n "$O24" ] && [ -n "$O24_LOOK" ] && python3 tools/look24.py $T   # r23 open mouths: look overrides (teeth sep / sides, paint.o24_lip_*, _o24.lipopen_keys)
[ -n "$O26" ] && [ -n "$O26_LOOK" ] && O24_LOOK="$O26_LOOK" python3 tools/look24.py $T   # r23 open3: look overrides (o26_rim, teeth / tongue tone)
[ -n "$M27" ] && [ -n "$M27_LOOK" ] && O24_LOOK="$M27_LOOK" python3 tools/look24.py $T   # r24 mouth: look overrides (o26_rim on + cavity colour, tongue fade); after the O26 look line
[ -n "$M29" ] && [ -n "$M29_LOOK" ] && O24_LOOK="$M29_LOOK" python3 tools/look24.py $T   # r26 mouth: open-pose albedo layer (paint.o29_*), lower-lip pose tone, tongue side fade
[ -n "$R27_LOOK" ] && O24_LOOK="$R27_LOOK" python3 tools/look24.py $T   # r24 ear: paint.ear_* look keys (ear shadow colour)
[ -n "$E28_LOOK" ] && O24_LOOK="$E28_LOOK" python3 tools/look24.py $T   # r25 eyes: painteye hl2_* (second catchlight, yaw-gated)
[ -n "$S25_LOOK" ] && python3 tools/look25.py $T   # r23 skin2: paint_skin look overrides (pore_amount); after look24, before the score; unset = q4
[ -n "$P26_PJTONE" ] && [ -f "$P26_PJTONE" ] && $BL -b build/$T.blend -P tools/pjtone26.py -- apply $T $P26_PJTONE $P26_PJTONE_ARGS 2>&1 | grep -E "^PJTONE26|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r23 lead3: profile-gated signed under-jaw / side-skin tone (vertex-colour alpha of o24 + look pj_*; frozen file); after sock24 / look steps, before normsmooth24; unset = q8
[ -n "$S24_NORM" ] && $BL -b build/$T.blend -P tools/normsmooth24.py -- $T ${S24_NORM_ARGS:-do=jaw,earroot} 2>&1 | grep -E "^NORMSMOOTH24|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r23 skin: custom-normal diffusion on the under-chin shelf (after jawsub / lipsub23, before export_base); unset = n5
[ -n "$W27_NORM" ] && $BL -b build/$T.blend -P tools/templenorm27.py -- $T $W27_NORM_ARGS 2>&1 | grep -E "^TEMPLENORM27|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r24 temple (ug7): custom-normal diffusion on the crease below the outer canthus; after normsmooth24, before export_base; unset = u3
[ -n "$E29_NORM" ] && $BL -b build/$T.blend -P tools/templenorm29.py -- $T $E29_NORM_ARGS 2>&1 | grep -E "^TEMPLENORM29|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r26 eyes: spatial (mm) custom-normal smoothing lateral of the outer eye corner (straight-sided shading patches); after templenorm27, before nsnorm27
[ -n "$K27_NSNORM" ] && $BL -b build/$T.blend -P tools/nsnorm27.py -- $T $K27_NSNORM_ARGS 2>&1 | grep -E "^NSNORM27|Error|line [0-9]" | grep -v "$F" | cut -c1-300   # r24 neck (uc10): custom-normal diffusion on the neck side / behind the ear (tendon ridges = the vertical bands); after normsmooth24, before export_base; unset = u1
$BL -b build/$T.blend -P tools/export_base.py -- $PWD/build/${T}_base.npz 2>&1 | grep -E "Error|line [0-9]" | grep -v "$F" | cut -c1-300
.venv/bin/python metric/run15.py $T 2>&1 | grep -v -E "$G"
