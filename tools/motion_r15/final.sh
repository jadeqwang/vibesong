#!/usr/bin/env bash
# motion_r15 final: ident post, dumps + metrics + plots, show-cam and trio close-up clips (current | r14 | r15), 540p, --mblur 8 --shutter 0.33
ENG=/home/jade/Documents/vibesong/engine; cd $ENG; export TMPDIR=$ENG/out/dev/tmp; PY=$ENG/../.venv/bin/python; R=$ENG/out/dev/motion_r15; C=$R/clips
out/dev/motion_r15/ident.sh post > $R/ident_post.log 2>&1; echo "ident: $(grep -c . $R/ident_post.log) lines"
for h in jade max charlie; do $R/dump.sh r15_$h "&cast=r10&pants=v1&walk=mix&phys=r15" $h; done
(cd $R/work && $PY metrics.py mix_jade r14_jade r15_jade mix_max r15_max mix_charlie r15_charlie > metrics_final.log 2>&1 && $PY plots.py)
F="--show main --res 960x540 --fps 30 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl --cast r10 --pants v1 --walk mix --mblur 8 --shutter 0.33 --from 81.4 --to 86.4 --audio"
declare -A Q=([cur]="" [r14]="--phys r14" [r15]="--phys r15"); declare -A QQ=([cur]="" [r14]="&phys=r14" [r15]="&phys=r15")
for v in cur r14 r15; do
  node render.js $F ${Q[$v]} --mp4 $C/show_$v.mp4 > $C/show_$v.log 2>&1; echo "show $v $(tail -1 $C/show_$v.log)"
  rm -rf $C/fr_$v; node $R/trio.mjs --out $C/fr_$v --from 81.4 --to 86.4 --fps 30 --res 960x540 --mblur 8 --shutter 0.33 --q "&pants=v1&walk=mix${QQ[$v]}" > $C/trio_$v.log 2>&1; echo "trio $v $(tail -1 $C/trio_$v.log)"
  ffmpeg -loglevel error -y -framerate 30 -i $C/fr_$v/f%04d.png -ss 81.4 -t 5.0 -i "$ENG/../inputs/The Vibe Coding song (一笔一画).mp3" -map 0:v -map 1:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest $C/trio_$v.mp4
  ffmpeg -loglevel error -y -framerate 7.5 -i $C/fr_$v/f%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p -r 30 $C/trio_${v}_q.mp4
done
echo FINAL DONE
