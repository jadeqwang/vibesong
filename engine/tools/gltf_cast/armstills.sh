#!/usr/bin/env bash
# guitar_natural: strumming-arm stills (front / right profile / 3-4) of max+charlie -> out/dev/guitar_nat/cu_<tag>/sheet.png
# usage: armstills.sh <tag> <gltf ver> [times]
ENG=/home/jade/Documents/vibesong/engine; cd $ENG; export TMPDIR=$ENG/out/dev/tmp; TAG=$1; GV=${2:-v3}; TS=${3:-83.5,85.8}; O=out/dev/guitar_nat/cu_$TAG
Q="&cast=r10&pants=v1&walk=mix&phys=r15&gltf=$GV"
for h in max charlie; do for d in "0,0.15,1:front" "-1,0.05,-0.3:side" "-0.6,0.5,0.6:rq"; do dir=${d%%:*}; n=${d##*:}; node tools/gltf_cast/closeup.mjs --out $O --t $TS --hero $h --bone Spine2 --dist 70 --dir $dir --local 1 --q "$Q" --tag $n > /dev/null 2>&1 & done; wait; done
T1=$(echo $TS | cut -d, -f1); T1=$(printf "%.3f" $T1)
ffmpeg -loglevel error -y -i $O/front_max_Spine2_$T1.png -i $O/side_max_Spine2_$T1.png -i $O/rq_max_Spine2_$T1.png -i $O/front_charlie_Spine2_$T1.png -i $O/side_charlie_Spine2_$T1.png -i $O/rq_charlie_Spine2_$T1.png -filter_complex "[0][1][2]hstack=3[a];[3][4][5]hstack=3[b];[a][b]vstack,scale=1440:-1" $O/sheet.png
echo $O/sheet.png
