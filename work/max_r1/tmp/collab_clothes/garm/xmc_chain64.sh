#!/bin/bash
# xmc6x garment chain on Fable's xmn10 body (T proxy build/xmn10T.glb). usage: xmc_chain64.sh TAG [CRISP_ARGS] [LAPEL_ARGS]
set -e
D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; cd $D
export XMC_FB=$D/build/xmn10T_fb.npz; PY=../../.venv/bin/python; B=build/xmn10T.glb; T=$1
if [ "$3" = "none" ]; then cp garm/xmc_suit_fit63.npz garm/xmc_suit_lap_$T.npz; else $PY garm/xmc_lapel.py garm/xmc_suit_fit63.npz garm/xmc_suit_lap_$T.npz $3; fi
$PY garm/xmc_crisp.py $B garm/xmc_suit_lap_$T.npz garm/xmc_suit_crisp_$T.npz $2
$PY garm/xmc_straight.py $B garm/xmc_suit_crisp_$T.npz garm/xmc_suit_str_$T.npz crotch_z=0.69 knee_z=0.44 ${STR_ARGS:-ease_knee=0.013 ease_thigh=0.010 hem_scale=0.92 hem_drop=0.035 break_amp=0.010}
$PY garm/xmc_symm.py garm/xmc_suit_str_$T.npz garm/xmc_suit_sym_$T.npz
$PY garm/xmc_takein.py $B garm/xmc_suit_sym_$T.npz garm/xmc_suit_take_$T.npz
$PY garm/xmc_cuff.py garm/xmc_suit_take_$T.npz garm/xmc_suit_cuff_$T.npz
$PY garm/xmc_tex.py garm/xmc_suit_cuff_$T.npz garm/tex yoke_z=1.225 period=0.029 slx=0.25 ${TEX_ARGS:-}
$PY garm/xmc_dress.py $B garm/xmc_suit_cuff_$T.npz ${SHOES:-garm/xmc_shoes_lib63.npz} build/${T}T.glb shoetex=${SHOETEX:-$D/garm/tex/xmc_shoes_lib_diffuse.png} hidefoot=${HIDEFOOT:-0.065} ${DRESS_ARGS:-}
$PY male/xmc_redress.py neck_fable/build/xmn10.glb build/xmn10_adapt.npz build/xmn10T_skin.npz build/${T}T.glb build/$T.glb
echo CHAIN_OK $T
