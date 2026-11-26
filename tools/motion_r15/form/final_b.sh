#!/usr/bin/env bash
# r15b final: dumps + metrics, ident post, v2 clips (show, trio, trio_q)
ENG=/home/jade/Documents/vibesong/engine; cd $ENG; export TMPDIR=$ENG/out/dev/tmp; PY=$ENG/../.venv/bin/python; R=$ENG/out/dev/motion_r15; C=$R/clips
for h in jade max charlie; do $R/dump.sh r15_$h "&cast=r10&pants=v1&walk=mix&phys=r15" $h; done
(cd $R/work && $PY metrics.py mix_jade r14_jade r15_jade mix_max r15_max mix_charlie r15_charlie > metrics_r15b.log 2>&1)
F="--show main --res 960x540 --fps 30 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl --cast r10 --pants v1 --walk mix --mblur 8 --shutter 0.33 --from 81.4 --to 86.4 --audio"
node render.js $F --phys r15 --mp4 $C/show_r15_v2.mp4 > $C/show_r15_v2.log 2>&1; echo "show $(tail -1 $C/show_r15_v2.log)"
rm -rf $C/fr_r15_v2; node $R/trio.mjs --out $C/fr_r15_v2 --from 81.4 --to 86.4 --fps 30 --res 960x540 --mblur 8 --shutter 0.33 --q "&pants=v1&walk=mix&phys=r15" > $C/trio_r15_v2.log 2>&1; echo "trio $(tail -1 $C/trio_r15_v2.log)"
ffmpeg -loglevel error -y -framerate 30 -i $C/fr_r15_v2/f%04d.png -ss 81.4 -t 5.0 -i "$ENG/../inputs/The Vibe Coding song (一笔一画).mp3" -map 0:v -map 1:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest $C/trio_r15_v2.mp4
ffmpeg -loglevel error -y -framerate 7.5 -i $C/fr_r15_v2/f%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p -r 30 $C/trio_r15_v2_q.mp4
$R/ident.sh post > $R/form/ident_r15b.log 2>&1; echo "ident ok $(grep -c 'max 0  >0: 0' $R/form/ident_r15b.log)/77"
echo FINALB DONE
