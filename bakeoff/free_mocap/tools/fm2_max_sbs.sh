#!/bin/bash
# fm2 MAX fork: side-by-side 540p review clip (now | new) with the song.  fm2_max_sbs.sh DIR_A DIR_B T0 OUT "LABEL_A" "LABEL_B"
# DIR_A / DIR_B hold f0000.png.. at 30 fps starting at song time T0.
set -e
A=$1; B=$2; T0=$3; OUT=$4; LA=$5; LB=$6; F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"; N=$(ls $A | grep -c '^f')
C0=$(python3 -c "print(round($T0*100))")
ffmpeg -loglevel error -y -framerate 30 -i $A/f%04d.${EXT:-png} -framerate 30 -i $B/f%04d.${EXT:-png} -ss $T0 -t $(python3 -c "print($N/30)") -i "$SONG" -filter_complex \
"[0:v]scale=960:540,drawtext=fontfile=$F:text='$LA':x=12:y=12:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.5[a];\
[1:v]scale=960:540,drawtext=fontfile=$F:text='$LB':x=12:y=12:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.5,\
drawtext=fontfile=$F:text='${FOOT:-LOOK TEST\: GVHMR, not shippable until ZJU permission}':x=12:y=h-40:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6[b];\
[a][b]hstack,drawtext=fontfile=$F:text='t %{eif\:trunc(($C0+n*100/30)/100)\:d}.%{eif\:mod(trunc($C0+n*100/30),100)\:d\:2}':x=w-130:y=12:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[o]" \
-map "[o]" -map 2:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest -movflags +faststart $OUT
ffmpeg -loglevel error -y -i $OUT -vf "setpts=3*PTS" -an -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart ${OUT%.mp4}_slow.mp4
