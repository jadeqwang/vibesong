#!/bin/bash
# Charlie on Max's body (xcc_mb*): full recipe. usage: recipe_mb.sh OUTTAG [GT=garment tag] (CPU; renders separately)
# 1 body: dock/try.sh mbb20 mb9286 "dock=1 hc=1.35 pmax=0 lam=0 ty=0.02 dz=0.02 z0=1.335 z1=1.35 lat=0 smooth=200 grow=1,6 radial=1 rad_lo=1.295 ns_lo=1.28 nsmooth=60 uvres=2 blend=0.02"
#   (male/xcc_rig_mb9286.npz = male/xcc_rigscale.py ../../../max_r1/tmp/collab_clothes/male/xmc_rig_m.npz OUT 0.9286)
#   then dock/neckexact.py ../../build/p29x1.glb build/xcc_mbb20.glb build/xcc_mbb20.glb (head bit-identity)
# 2 garments: ./chain_mb.sh mbb20 male/xcc_rig_mb9286.npz ; PART2=1 GT=mbb20n5 NOUT=5 ./chain_mb.sh mbb20 male/xcc_rig_mb9286.npz
# 3 this script: tee texture fix + dress + neck/arm fixes
set -e; cd "$(dirname "$0")"; P=../../.venv/bin/python; T=mbb20; O=$1; G=${2:-mbb20n5}
export XCC_BODY=build/xcc_${T}R.glb XCC_CAM=male/xcc_cam2_$T.json XCC_ROMPOSES=male/rom_$T.json
$P hemfix3.py tex/tee_${G}p6.png tex/tee_${G}p5_have.npy tex/tee_${G}p9.png
sed "s#tex/tee_${G}p7.png#tex/tee_${G}p9.png#" spec_${G}w.json > spec_${G}w9.json
$P dress.py garments_${G}w2.npz spec_${G}w9.json build/xcc_${T}R.glb build/$O.glb | tail -c 160
$P dock/napefix.py build/$O.glb build/$O.glb neckline_$T.npz -0.012
$P dock/armtone.py build/$O.glb build/$O.glb
$P dock/armproxy.py build/$O.glb garments_${G}w2.npz build/$O.glb 0.05
cp build/xcc_${T}_base.npz build/${O}_base.npz; echo RECIPE_DONE $O look_$G.json
