#!/bin/bash
# two-pass body build: geometry pass -> MaxBody skin texture (xmc_bodytex.py) -> final build with the texture. usage: xmc_build2.sh TAG [rigbody args...]
set -e; D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; PY=$D/../../.venv/bin/python; TAG=$1; shift
cd $D; $PY male/xmc_rigbody.py ../../build/r24x1.glb male/xmc_rig_m.npz build/${TAG}_p1.glb "$@" | grep -E "LOFT2|DOCK" || true
mv build/${TAG}_p1_maxbody.npz build/${TAG}_maxbody.npz; rm -f build/${TAG}_p1.glb build/${TAG}_p1_rigbody.json
$PY male/xmc_bodytex.py ../../build/r24x1.glb build/${TAG}_maxbody.npz garm/tex/${TAG}_skin.png ${BODYTEX_ARGS} | tail -1
$PY male/xmc_rigbody.py ../../build/r24x1.glb male/xmc_rig_m.npz build/${TAG}.glb "$@" tex=$D/garm/tex/${TAG}_skin.png | grep -c RIGBODY
