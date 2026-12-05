#!/bin/bash
# sw8.sh 'TAG args' ... : like sw12.sh but on the hm8 recipe (hm8.sh TAG args)
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; tags=""
for a in "$@"; do set -- $a; t=$1; shift; tags="$tags $t"; (./hm8.sh $t "$@" 2>&1 | grep -E "Error|^  File" ) & done; wait
for t in $tags; do rm -f ../build/$t.glb; ./z12.sh $t > /dev/null; echo "$t z8 $(sed -E 's/.*core lpips ([0-9.]+).*/\1/' out/z12_$t.log | tr '\n' ' ')"; ./face12.sh $t > /dev/null; ./fs12.sh $t; done
