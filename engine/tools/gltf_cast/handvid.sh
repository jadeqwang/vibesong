#!/usr/bin/env bash
# guitar_natural: hands/arm close-up video of one hero (3/4 front, Spine1-aimed), 81.4-86.4 @30 fps -> out/dev/guitar_nat/hv/<hero>_<tag>.mp4
# usage: handvid.sh <hero> <gltf ver> <tag>
ENG=/home/jade/Documents/vibesong/engine; cd $ENG; export TMPDIR=$ENG/out/dev/tmp; H=$1; GV=$2; TAG=$3; O=out/dev/guitar_nat/hv/fr_${H}_$TAG; mkdir -p $O
TS=$(python3 -c "print(','.join('%.4f'%(81.4+i/30) for i in range(150)))")
node tools/gltf_cast/closeup.mjs --out $O --t $TS --hero $H --bone Spine1 --dist 60 --dir -0.35,0.15,1 --local 1 --res 640x480 --q "&cast=r10&pants=v1&walk=mix&phys=r15&gltf=$GV" > $O.log 2>&1
SONG="$ENG/../inputs/The Vibe Coding song (一笔一画).mp3"
ffmpeg -loglevel error -y -framerate 30 -pattern_type glob -i "$O/${H}_*.png" -ss 81.4 -t 5.0 -i "$SONG" -map 0:v -map 1:a -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -shortest out/dev/guitar_nat/hv/${H}_$TAG.mp4
echo out/dev/guitar_nat/hv/${H}_$TAG.mp4
