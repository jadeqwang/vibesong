#!/usr/bin/env bash
# engine_gltf renders: show + trio cameras 81.4-86.4 (same as the bake-off page clips: 960x540, 30 fps, --mblur 8 --shutter 0.33, + song)
# usage: render.sh <tag> [extra render.js flags]   -> out/dev/engine_gltf/clips/{show,trio}_<tag>.mp4
set -e; ENG=/home/jade/Documents/vibesong/engine; cd $ENG; export TMPDIR=$ENG/out/dev/tmp; C=$ENG/out/dev/engine_gltf/clips; TAG=${1:-v1}; mkdir -p $C
SONG="$ENG/../inputs/The Vibe Coding song (一笔一画).mp3"
F="--show main --res 960x540 --fps 30 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl --cast r10 --pants v1 --walk mix --phys r15 --mblur 8 --shutter 0.33 --from 81.4 --to 86.4 --audio"
if [ "${CAMS:-show trio}" != trio ]; then node render.js $F --gltf ${GV:-v1} $2 --mp4 $C/show_$TAG.mp4 > $C/show_$TAG.log 2>&1; echo "show $(tail -1 $C/show_$TAG.log)"; fi
if [ "${CAMS:-show trio}" != show ]; then
rm -rf $C/fr_$TAG; node tools/gltf_cast/trio.mjs --out $C/fr_$TAG --from 81.4 --to 86.4 --fps 30 --res 960x540 --mblur 8 --shutter 0.33 --q "&pants=v1&walk=mix&phys=r15&gltf=${GV:-v1}$3" > $C/trio_$TAG.log 2>&1; echo "trio $(tail -1 $C/trio_$TAG.log)"
ffmpeg -loglevel error -y -framerate 30 -i $C/fr_$TAG/f%04d.png -ss 81.4 -t 5.0 -i "$SONG" -map 0:v -map 1:a -frames:v 150 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest $C/trio_$TAG.mp4
fi
echo RENDER DONE $TAG
