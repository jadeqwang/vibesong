#!/bin/bash
# Charlie on Max's body, round 2 (xcc20+; xcc19 = recipe_mb.sh). usage: recipe_mb2.sh OUTTAG [G=mbb20n5] [BAND=8]  (CPU)
# + dock/hemplane.py (planar sleeve hems perpendicular to the arm), dock/teeshoulder.py (tee clears the trapezius when the arms come down), dock/hemband.py (no hem teeth),
#   dock/teehang.py (tee hangs straight chest->hem, no hourglass), dock/sleevew.py (sleeve skin weights from the arm: no arm
#   through the sleeve hem = no ragged sleeve ends), dock/teechroma.py (no teal/red specks), napefix band + dock/neckskin.py (no necklace line)
set -e; cd "$(dirname "$0")"; P=../../.venv/bin/python; T=mbb20; O=$1; G=${2:-mbb20n5}; BAND=${3:-8}
export XCC_BODY=build/xcc_${T}R.glb XCC_CAM=male/xcc_cam2_$T.json XCC_ROMPOSES=male/rom_$T.json
B=w2; SPECB=""
if [ -n "${BOOTS:-}" ]; then   # xcc26+: refit boots (darker, lower shaft), straight-leg jeans, longer break over the boot
  $P -I boots/fitboot.py garments_${G}i.npz garments_${G}wb.npz tex/boots_work_${G}b.png ${BOOT_LS:-1.0} ${BOOT_HS:-1.0} ${BOOT_DL:--40} ${BOOT_YAW:-0} ${BOOT_WS:-1.0} ${BOOT_DZ:-0} | tail -n 1
  env -u XCC_BODY $P dock/bootw.py garments_${G}wb.npz build/xcc_${T}R.glb garments_${G}wb.npz ${BOOTW_Y0:-0.05} ${BOOTW_RAMP:-0.04}
  env -u XCC_BODY $P dock/jeansstraight.py garments_${G}wb.npz build/xcc_${T}R.glb garments_${G}wbs.npz ${JEANS_K:-0.92}
  $P boots/jeansover.py garments_${G}wbs.npz garments_${G}w2b.npz boots_work 0.004 ${JEANS_OVER:-0.06} | tail -n 1
  $P dock/bootcut.py garments_${G}w2b.npz garments_${G}w2b.npz ${BOOTCUT_KEEP:-0.015}
  B=w2b; SPECB="s#tex/boots_work_${G}.png#tex/boots_work_${G}b.png#;"
fi
$P hemfix3.py tex/tee_${G}p6.png tex/tee_${G}p5_have.npy tex/tee_${G}p9.png
$P dock/teechroma.py tex/tee_${G}p9.png tex/tee_${G}p10.png
$P dock/hemband.py tex/tee_${G}p10.png garments_${G}$B.npz tex/tee_${G}p11.png ${HEMBAND:-0.04}
$P dock/jeanspad.py tex/jeans_${G}p6.png tex/jeans_${G}p7.png
sed "${SPECB}s#tex/tee_${G}p7.png#tex/tee_${G}p11.png#;s#tex/jeans_${G}p6.png#tex/jeans_${G}p7.png#" spec_${G}w.json > spec_${G}w11.json
$P dock/teehang.py garments_${G}$B.npz garments_${G}w3.npz ${HANG_YC:-1.06} ${HANG_AL:-1.0} 48 build/xcc19.glb male/shots_jc_$T.json xcc_body_p2 ${HANG_CLR:-0.012}
env -u XCC_BODY $P dock/hemplane.py garments_${G}w3.npz build/xcc_${T}R.glb garments_${G}w3h.npz ${HEM_T:-max}
env -u XCC_BODY $P dock/teeshoulder.py garments_${G}w3h.npz build/xcc_${T}R.glb garments_${G}w3s.npz ${SH_CL:-0.012} ${SH_X0:-0.05}
env -u XCC_BODY $P dock/sleevew.py garments_${G}w3s.npz build/xcc_${T}R.glb garments_${G}w4.npz 0.15 0.04 32
$P dock/teesmooth.py garments_${G}w4.npz garments_${G}w5.npz ${SMOOTH_IT:-0}
if [ -n "${HEM_DF:-}" ]; then $P dock/hemlevel.py garments_${G}w5.npz garments_${G}w5.npz $HEM_DF ${HEM_DB:-0.09} ${HEM_YTOP:-0.98}; fi   # xcc29+: drawn hem height
if [ -n "${SEAT_IT:-}" ]; then TS_KEY=suit04_jeans TS_YMAX=${SEAT_YMAX:-0.95} TS_ZMAX=${SEAT_ZMAX:-0.0} $P dock/teesmooth.py garments_${G}w5.npz garments_${G}w5.npz $SEAT_IT 0.5 -0.53 ${SEAT_YMIN:-0.70}; fi   # xcc29: jeans seat crumple (dark patch)
$P dress.py garments_${G}w5.npz spec_${G}w11.json build/xcc_${T}R.glb build/$O.glb | tail -c 160
$P dock/napefix.py build/$O.glb build/$O.glb neckline_$T.npz ${NAPE_MG:--0.012} $BAND
$P dock/armtone.py build/$O.glb build/$O.glb
$P dock/armproxy.py build/$O.glb garments_${G}w5.npz build/$O.glb 0.05
$P dock/neckskin.py build/$O.glb neckline_$T.npz build/$O.glb ${NECK_NI:-0.01}
$P dock/sleevepen.py build/$O.glb male/shots_jc_$T.json xcc_close_front | tail -2
PEN_REGION=shoulder $P dock/sleevepen.py build/$O.glb male/shots_jc_$T.json xcc_close_front | tail -2
cp build/xcc_${T}_base.npz build/${O}_base.npz; echo RECIPE_DONE $O look_$G.json
