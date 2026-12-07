#!/bin/bash
# xmn neck-dock build (one pass): xmn_build.sh TAG [extra xmn_neck params k=v ...]  -> neck_fable/build/TAG.glb (+ _skin.png, _maxbody.npz, _rigbody.json)
set -e; D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; PY=$D/../../.venv/bin/python; TAG=$1; shift
cd $D/neck_fable; $PY xmn_rigbody.py ../../../build/r24x1.glb ../male/xmc_rig_m.npz build/${TAG}.glb attach=1 s=0.9418 z0=1.31 z1=1.36 dz=-0.008 loft=1 smv=1 bridge=1 "$@" | grep -E "NECK|Traceback|Error|assert" || true
ls -la build/${TAG}.glb
