#!/bin/bash
# r6/deliver.sh TAG BASE : copy the eye-tailed GLB to build/max_r1.glb + the viewer; .blend = BASE's blend (eye tail is GLB-level: re-run r6/tools/eyetail.py after any blend export)
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; B=$2
cp build/$T.glb ../../docs/pages/jade_char_local/media/3d/max_r1.glb && cp build/$T.glb build/max_r1.glb && cp build/$B.blend build/max_r1.blend && cp build/${T}_look.json build/max_r1_look.json && echo DELIVERED $T blend $B
