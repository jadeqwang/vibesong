#!/bin/bash
# final23.sh TAG : r22 MERGE recipe = final22 (m5) + r22 branch steps as they are adopted (prep23.sh + build23.sh; every step env-gated, unset = m5); then expressions.
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; T=$1
export S22_EARGAIN=$PWD/build/ear22_gain_m1.npz E21_LID=1 E21_MIRZ=1 E21_TUCK=1 E21_FILL=1 COVSKIP=0.004 E22_MEMB=1 E22_MEMB_ARGS=d1=60 KEEPGROW=9 SKINGROW=24
# r22 skin (nd6): drawn neck tone (frozen mask) + tragus yellow streak
export S23_NECK=${S23_NECK-1} S23_NECKMASK=$PWD/build/neck23_mask_n1merge.npz S23_NECK_ARGS=${S23_NECK_ARGS-alb=0.5} S23_TRAGUS=${S23_TRAGUS-1} S23_TRAGUS_ARGS="${S23_TRAGUS_ARGS-g0=0.692 tg=0.004}"
# r22 eyes (nb5): limbus-hole 3/4 cards + view-dependent iris warp (E23_OFF=1 skips)
[ -z "$E23_OFF" ] && export E23_WARP=${E23_WARP:-1} E23_IRISCARD=${E23_IRISCARD:-q34} E23_HOLEIN=${E23_HOLEIN:-2.5}
# r22 open mouths (M23_OFF=1 = m5 recipe exactly): rim roll + side widening (liprim21), rim subdivision (lipsub23), corner texel clean (rimclean23), CC0 library teeth/gums/tongue (mouth23_lib); the m5 sock ramp stays (a fully dark sock, OM20LOOK="r0=-0.45 rspan=0.3", shows as a dark speck at the neutral 3/4 mouth corners)
if [ -z "$M23_OFF" ]; then
export M23_ROLL=1 M23_WIDE=0.6 M23_LIPSUB=1 M23_RIMCLEAN=1 M21_RIMARGS="cornit=8"
export M23_LIB=$PWD/dl/blender_hbm/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend M23_LIB_ARGS="gdepth=0.022 libtilt=0.26 libtw=1.25 libdome=0.004 show=0.0065"
export M23_LOOK="{'MH_Teeth': {'gum_amount': 1.0, 'col': [0.85, 0.76, 0.73], 'gum_col': [0.30, 0.10, 0.08]}, 'MH_Tongue': {'col': [0.84, 0.42, 0.40], 'depth_amount': 0.95, 'sheen': 0.05, 'form': 0.4}}"
fi
# r22 nose (na7): philtrum fairing + alar uv islands + nosepaint23 (N23_OFF=1 skips)
[ -z "$N23_OFF" ] && export N23=1 N23_FAIR=1 N23_ALARUV=$PWD/build/alar23_zone_n4.npz
export N23_PAINT_ARGS="${N23_PAINT_ARGS-ucx=0.0125 frontw=2 med=7 facen=1 fsg=9}"   # r23 nose2 (rb6): seen-test on the geometric normal + wide fill on the alar islands (near-wing tick in q34_l); was "ucx=0.0125 frontw=2 med=7" in q4;   # r22 lead (n5): median on the alar island texels (far-wing dashed tick in q34_l)
# r23 open mouths (O24_OFF=1 = n5 recipe exactly): sock24 (constant bag normal, per-tooth uv, gum flag fix, lip masks as vertex colour) + look24 + teeth show per key / tongue tilt
if [ -z "$O24_OFF" ]; then
export O24=1 O24_ARGS="${O24_ARGS-gumfix=1}" O24_BL="${O24_BL-osurp=0.75 libtilt=0.33}"
[ -z "${O24_LOOK+x}" ] && export O24_LOOK="{'MH_Teeth': {'sep_amount': 0.25, 'sep_w': 0.7, 'depth0': 0.1, 'depth1': 0.75, 'gum_col': [0.68, 0.32, 0.26]}, 'MH_Tongue': {'col': [0.81, 0.38, 0.34]}, 'paint': {'o24_lip_r': 0.22, 'o24_lip_g': 0.42, 'o24_lip_b': 0.55, 'o24_low_r': -0.03, 'o24_low_g': -0.12, 'o24_low_b': -0.10}, '_o24': {'lipopen_keys': {'x_sing': 1.0, 'x_surprised': 1.0, 'u_mouth-open': 1.0}}}"
fi
# r23 closed mouth (pa3; M24_OFF=1 skips): commissure parting clamped inside the outer lip loop (liprim21 M24_CORNER), blended lip projection (lippaint24), rimclean without the texel transplant
[ -z "$M24_OFF" ] && export M24_CORNER=${M24_CORNER-1} M24_LIPBLEND=${M24_LIPBLEND-1} M24_LIPBLEND_ARGS="${M24_LIPBLEND_ARGS-pw=3 fw=4}" M23_RIMCLEAN_ARGS="${M23_RIMCLEAN_ARGS-mix=0 sig=0.6}"
# r23 skin (pd10): under-chin / ear-root custom-normal diffusion + neck albedo share (S24_NORM= S24_NECKALB= give back n5)
export S24_NORM=${S24_NORM-1} S24_NECKALB=${S24_NECKALB--1.0}
# r25 eyes (r25e6; E28_OFF=1 skips): eyeball texture without the baked lid-line chord (eyeauth20 E28_VIS), 3/4 eyeball limbus under the card ring (warp grow 1.06), canthus normal zone from 11 mm (crease line off the outer corner), look-only second catchlight gated by yaw (paint_eye hl2_*; lead: radius .0175 -> .011, the drawn second highlight is the small one)
if [ -z "$E28_OFF" ]; then export E28_VIS=${E28_VIS-6} W27_NORM_ARGS="${W27_NORM_ARGS-x0=0.011 x1=0.015 it=60}" E23_WARP_ARGS="${E23_WARP_ARGS-grow=1.06}"
[ -z "${E28_LOOK+x}" ] && export E28_LOOK="{'painteye': {'hl2_amount': 1.0, 'hl2_u': 0.7383, 'hl2_v': 0.4268, 'hl2_r': 0.011, 'hl2_ax': 1.6, 'hl2_yaw': -20.47}}"
fi
# r26 eyes (r26e6; E29_OFF=1 skips): mm-space normal smoothing lateral of the outer corner, soft far-eye hair keep-off, feathered nasal skin band (inner-corner fleck), temple27 field blur
[ -z "$E29_OFF" ] && export E29_NORM=${E29_NORM-1} E29_OTHERSOFT=${E29_OTHERSOFT-3} E29_NASAL=${E29_NASAL-12,24} W27_TEMPLE_ARGS="${W27_TEMPLE_ARGS-tsm=14}"
# r23 eyes (pc7; E24_OFF=1 skips): tilted iris plane in the eyeball + 3/4 gazes on the drawn limbus (prep, eyecap24), limbus-ellipse card holes, shader warp reduced to a top-up (E24_NOWARP=1 drops it)
if [ -z "$E24_OFF" ] && [ -z "$E23_OFF" ]; then export E24_CAP=1 E24_ELL=1 E23_HOLEIN=${E24_HOLEIN:-5} E23_HOLESOFT=${E23_HOLESOFT-1.5} E23_WARP_ARGS="${E23_WARP_ARGS-grow=1.0}"; [ -n "$E24_NOWARP" ] && unset E23_WARP; fi
# r23 skin2 (rd*): rounded lobe web (frozen displacement, tools/lobe25.py) + pore dots (paint_skin pore_amount); S25_LOBE= S25_LOOK= give back q4
export S25_LOBE=${S25_LOBE-$PWD/build/lobe25_disp_rd1.npz} S25_LOOK="${S25_LOOK-}"   # Jade 12-05: NO pore grain for Jade (pore_amount stays 0; rd3 used 0.06)
# r23 pjaw (rj3; J25_OFF=1 skips): under-jaw / neck-side fairing (jawneck25) + profile chin / under-chin / neck-front back on the drawn profile outlines (profsil re-run) after the r21 neck fairing
[ -z "$J25_OFF" ] && export J25_PROFSIL=${J25_PROFSIL-1} J25_JAWNECK=${J25_JAWNECK-1}
# r23 hair r8 (i20) + skinclean hair-exposure source rebuilt on i20 (SKCNPZ; the file is frozen from the first-pass build q8a)
export HAIRBLEND=${HAIRBLEND:-$PWD/build/hair3_snap_hm8.blend} HAIRLOOK=${HAIRLOOK:-$PWD/build/hair3_look_snap_hm8.json}   # r25: hm8 (side-bang lock); r24: hm7n (no chest locks; r11 shader); was l10
export SKCNPZ=${SKCNPZ:-build/skc_hm8_base.npz}   # r25: hm8 source; r24 hm7n: exposure source rebuilt on hm7n (was build/skc_i20_base.npz)
# r23 open3 (tb8; O26_OFF=1 skips): soft cavity edge (inner-rim mask COLOR.b + paint_skin o26_*), teeth tone / height, tongue seam
if [ -z "$O26_OFF" ]; then export O26=1 O26_ARGS="${O26_ARGS-tup=1.0 r0=5.4 r1=7.8 cshift=0.2 cw=0.012 lowk=0.35 tsx=1.3}"
[ -z "${O26_LOOK+x}" ] && export O26_LOOK="{'paint': {'o26_rim': 0.0, 'o26_dr': 0.026, 'o26_dg': 0.0035, 'o26_db': 0.0016, 'o26_a0': 0.05, 'o26_a1': 0.95}, 'MH_Teeth': {'col': [0.89, 0.85, 0.83]}, 'MH_Tongue': {'groove': 0.08, 'groove_w': 0.11, 'dark': [0.19, 0.055, 0.03]}}"
fi
# r23 hair r10 (l10; needs godot/shaders/film_hair3.gdshader = hair3/godot/shaders/film_hair3.gdshader, copied 12-05 11:25; i20 copy tmp/r26_lead/bak/film_hair3_i20.gdshader): defaults above changed i20 -> l10
# r23 eyes3 (tc6; E26_OFF=1 skips): 3/4 card hole 4 px inside the mesh lids (pale arc across the lower iris), lash-matte speck filter (tick above the crease), smoothed hole outline
[ -z "$E26_OFF" ] && export E23_EVERODE=${E23_EVERODE-9} E26_SMOOTH=${E26_SMOOTH-9} E26_SPECK=${E26_SPECK-10}
# r23 nfill (rn4; K25_OFF=1 skips): stale side texels exposed by hair i20 cleaned + frozen neck-side gain
[ -z "$K25_OFF" ] && export K25_NFILL=1 K25_NFILL_ARGS="${K25_NFILL_ARGS-gain=$PWD/build/nfill25_gain_rn3.npz}"
# r23 lead3 (s2): profile-gated tone term (tools/pjtone26.py; P26_PJTONE= gives back q8). The frozen file is solved on a build WITHOUT the term (solve TAG fresh -> apply on a clone -> solve clone = refine) and must be re-solved when the side-skin texture changes
export P26_PJTONE=${P26_PJTONE-$PWD/build/pjtone26_frozen.npz}
# r24 neck (uc10; K27_OFF=1 skips): undrawn side-skin fill (tools/nside27.py) + neck-side normal diffusion (tools/nsnorm27.py)
[ -z "$K27_OFF" ] && export K27_NSIDE=1 K27_NSIDE_ARGS="${K27_NSIDE_ARGS-fill=1 unv0=0.35 unv1=0.55 gh=0.02}" K27_NSNORM=1 K27_NSNORM_ARGS="${K27_NSNORM_ARGS-it=30}"
# r24 mouth (uf6; M27_OFF=1 skips): open-mouth rim fade back ON with a wider ramp + drawn cavity colour, tongue reshaped in the open keys (tools/open27.py), tongue fade to the cavity colour (paint_mouth side_amount); M27_LIPTIP=1: nose3's liptip26 as the LAST prep line
if [ -z "$M27_OFF" ]; then export M27=1 M27_ARGS="${M27_ARGS-fwd=2 wf=0.1 rise=2.5 tip=0.5}" O26_ARGS="${M27_O26_ARGS-tup=1.0 r0=3.5 r1=8.5 cshift=0.2 cw=0.012 lowk=0.0 tsx=1.3}"
[ -z "${M27_LOOK+x}" ] && export M27_LOOK="{'paint': {'o26_rim': 1.0, 'o26_dr': 0.021, 'o26_dg': 0.003, 'o26_db': 0.0015}, 'MH_Tongue': {'dark': [0.157, 0.04, 0.02], 'depth0': 0.0, 'depth1': 0.9, 'depth_amount': 1.0, 'side_amount': 0.9, 'side_w': 0.18}}"
fi
# r26 mouth (r26m1; M29_OFF=1 skips): corner relax of the open keys + open-pose replacement albedo layer (frozen build/open29_layer_r26.png, blended by o24_lipopen) + lower-lip pose tone + tongue side fade
if [ -z "$M29_OFF" ]; then export M29=1 M29_ARGS="${M29_ARGS-}"
[ -z "${M29_LOOK+x}" ] && export M29_LOOK="{'paint':{'o29_tex':'$PWD/build/open29_layer_r26.png','o29_amount':1.0,'o29_mode':1.0,'o29_nofade':0.6,'o24_low_r':-0.09,'o24_low_g':-0.30,'o24_low_b':-0.28},'MH_Tongue':{'side_w':0.08,'side_amount':1.0}}"
fi
# r24 eyes (ue2; E27_OFF=1 skips): drawn-opening mask + lower limbus half (lidfit target + card hole: round lower iris edge, lower lid ~1 mm down), wider opaque drawn-skin card band (crease tick, pale lid patch, tear-duct blob), multi-start 3/4 smile camera solve
[ -z "$E27_OFF" ] && export E27_OPEN=${E27_OPEN-1} E27_BAND=${E27_BAND-16,24,8,14} E27_QCAM=${E27_QCAM-1}
# r24 ear (ub11 / ub12; R27_OFF=1 skips): clean ear albedo x fine mesh cavity (frozen patch) with the old front / 3/4 look kept in the view-gated mask, ear islands with their own shadow colour + neutral bias (tools/earpaint27.py; paint_skin ear_*). R27_EAR (default EMPTY = no relief; build/ear27_disp_h4.npz = inward-only library relief, tools/ear25.py) is the lead's A/B
# r26 ear (r26r5 patch b; R29_OFF=1 skips = r24 ear paint): drawn profile ear on a flat clean tone (earpaint29 solve, frozen) + frozen front / 3/4 ear mask (earmask29), ear_bias .5
if [ -z "$R29_OFF" ]; then export R27_EARPAINT=${R27_EARPAINT-$PWD/build/ear29_paint_b.npz} R27_EARPAINT_ARGS="${R27_EARPAINT_ARGS-env=1.0 esig=1.5 ebias=0.5 ear_v=0.8645 ecol=1.67,2.60,2.99 eu=0.345,0.655}" R29_EARMASK=${R29_EARMASK-$PWD/build/ear29_mask_b.npz} R29_EARROOT=${R29_EARROOT-$PWD/build/earroot29_zone.npz} R29_EARROOT_ARGS="${R29_EARROOT_ARGS-rad=9}"
[ -z "${R27_LOOK+x}" ] && export R27_LOOK="{'paint': {'ear_amount': 1.0, 'ear_bias': 0.5, 'ear_v': 0.8645, 'ear_r': 1.67, 'ear_g': 2.60, 'ear_b': 2.99, 'ear_u0': 0.345, 'ear_u1': 0.655}}"
fi
if [ -z "$R27_OFF" ]; then export R27_EARPAINT=${R27_EARPAINT-$PWD/build/ear27_paint_c.npz} R27_EARPAINT_ARGS="${R27_EARPAINT_ARGS-env=1.0 esig=1.5 ebias=0.3 ear_v=0.8645 ecol=1.67,2.60,2.99 eu=0.345,0.655}" R27_EAR=${R27_EAR-}
[ -n "$R27_EARPAINT" ] && [ -z "${R27_LOOK+x}" ] && export R27_LOOK="{'paint': {'ear_amount': 1.0, 'ear_bias': 0.3, 'ear_v': 0.8645, 'ear_r': 1.67, 'ear_g': 2.60, 'ear_b': 2.99, 'ear_u0': 0.345, 'ear_u1': 0.655}}"
fi
# r24 temple (ug7; W27_OFF=1 skips): skin beside the outer eye corners cleaned of baked hair (tools/temple27.py) + canthus crease normal diffusion (tools/templenorm27.py). Costs front lpips ~+.012 until the hair has the drawn side-bang lock there (hair is hair, skin is skin: Jade)
[ -z "$W27_OFF" ] && export W27_TEMPLE=${W27_TEMPLE-1} W27_NORM=${W27_NORM-1}
# r25 chin (C28_OFF=1 skips): chin28 top-view rounding
[ -z "$C28_OFF" ] && export C28_CHIN=${C28_CHIN-1} C28_CHIN_ARGS="${C28_CHIN_ARGS-k=5}"
(./prep23.sh $T && ./build23.sh $T eyes=1,0 closedcards) > log/build23_$T.log 2>&1
[ -z "$E24_NOQSMILE" ] && tools/qsmile24.sh $T > log/qsmile24_$T.log 2>&1   # r23 eyes: 3/4 smile shot (own score file; before expr.sh)
E21_PIV=$PWD/build/${T}_eyepiv.npz merge20/expr.sh $T > log/expr23_$T.log 2>&1
echo FINALDONE $T   # standalone tools that pose the eyes (region.py, eyediag, gazesweep) need E21_PIV=build/TAG_eyepiv.npz E21_TUCK=1 E21_FILL=1
