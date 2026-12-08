#!/bin/bash
# try.sh TAG 'RIGJSON' [rigbody k=v ...] : MPFB female rig -> dock under the pin head -> CPU sheet view/_cpu_TAG.jpg
set -e; cd /home/jade/Documents/vibesong/work/jade_r15/tmp/collab_body; T=$1; RJ=$2; shift 2
~/opt/blender-4.5.17-linux-x64/blender -b --offline-mode --factory-startup -P jb_rig.py -- rig/$T.npz "$RJ" 2>&1 | grep -E "JBRIG|Error|Traceback" || true
../../.venv/bin/python jb_rigbody.py rig/$T.npz build/$T.glb zc=1.352 keep_dz=0.005 "$@" 2>&1 | grep -E "RIGBODY|Error|Traceback" | cut -c1-900
../../.venv/bin/python tools/cpusheet.py build/$T.glb view/_cpu_$T.jpg
