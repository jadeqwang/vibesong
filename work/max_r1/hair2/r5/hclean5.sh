#!/bin/bash
# r5/hclean5.sh TAG.. : delete an M4-clone hair test (build/TAG.glb, _base.npz, _shots.json, _look.json, metric/out/TAG)
cd /home/jade/Documents/vibesong/work/max_r1
for T in "$@"; do case $T in h5*) ;; *) echo "refuse $T (only h5* tags)"; continue;; esac; rm -rf build/$T.glb build/${T}_base.npz build/${T}_shots.json build/${T}_look.json build/${T}_expr_shots.json metric/out/$T; done
