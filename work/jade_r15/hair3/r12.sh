#!/bin/bash
# r12.sh TAG [k=v ...] : r12 build on face build u5A = hm.sh with the hm7n recipe (+ overrides) -> out/TAG_hair.blend + out/TAG.glb (CPU only). GEN=0 reuses the hair blend.
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; export BASE8=u5A; T=$1; shift
./hm.sh $T crown=1 long=0 nedge=5 cap_eb=0.026 ul_y=-0.014 nstray=0 nfly=5 fp9=1 f9_y=-0.006 f9_nf=0 "$@"
