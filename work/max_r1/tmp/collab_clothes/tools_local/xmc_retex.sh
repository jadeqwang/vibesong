#!/bin/bash
# re-run tex + dress + redress for a new tag from an existing cuff npz (no geometry change). usage: xmc_retex.sh SRC_TAG NEW_TAG
cd /home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; D=$PWD; PY=../../.venv/bin/python; B=build/xmn10T.glb; S=$1; T=$2
export XMC_FB=$D/build/xmn10T_fb.npz
cp garm/xmc_suit_cuff_$S.npz garm/xmc_suit_cuff_$T.npz
$PY garm/xmc_tex.py garm/xmc_suit_cuff_$T.npz garm/tex yoke_z=1.225 period=0.029 slx=0.25 ${TEX_ARGS:-} > audit/retex_$T.log 2>&1 || exit 1
$PY garm/xmc_dress.py $B garm/xmc_suit_cuff_$T.npz ${SHOES:-garm/xmc_shoes_lib63.npz} build/${T}T.glb shoetex=${SHOETEX:-$D/garm/tex/xmc_shoes_lib_diffuse.png} hidefoot=${HIDEFOOT:-0.065} ${DRESS_ARGS:-} >> audit/retex_$T.log 2>&1 || exit 1
$PY male/xmc_redress.py neck_fable/build/xmn10.glb build/xmn10_adapt.npz build/xmn10T_skin.npz build/${T}T.glb build/$T.glb >> audit/retex_$T.log 2>&1 || exit 1
echo RETEX_OK $T
