#!/bin/bash
# sw12.sh 'TAG args' 'TAG args' ... : r12 sweep: builds in parallel (CPU), then per tag z12.sh (temple zooms) + face12.sh (full metric), summary lines
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; B="nedge=0 shelo=1.0 sbang=1"; tags=""
for a in "$@"; do set -- $a; t=$1; shift; tags="$tags $t"; (./r12.sh $t $B "$@" 2>&1 | grep -E "Error|^  File" ) & done; wait
for t in $tags; do rm -f ../build/$t.glb; ./z12.sh $t > /dev/null; echo "$t z8 $(sed -E 's/.*core lpips ([0-9.]+).*/\1/' out/z12_$t.log | tr '\n' ' ')"; ./face12.sh $t > /dev/null; ./fs12.sh $t; done
