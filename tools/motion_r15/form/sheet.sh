#!/usr/bin/env bash
# sheet.sh <show.mp4> <trio_frames_dir> <out.png> : 2 rows (show / trio) x 12 times 81.6..86.0 step 0.4
S=$1; T=$2; O=$3; TMP=$(mktemp -d); i=0
for t in 81.6 82.0 82.4 82.8 83.2 83.6 83.9 84.1 84.3 84.6 85.2 86.0; do
  ss=$(python3 -c "print($t-81.4)"); k=$(python3 -c "print('%04d'%round(($t-81.4)*30))")
  ffmpeg -loglevel error -y -ss $ss -i $S -frames:v 1 -vf "scale=480:270,drawtext=text='$t':x=8:y=8:fontsize=22:fontcolor=yellow" $TMP/s$i.png
  ffmpeg -loglevel error -y -i $T/f$k.png -vf "scale=480:270,drawtext=text='$t':x=8:y=8:fontsize=22:fontcolor=yellow" $TMP/t$i.png
  i=$((i+1)); done
ffmpeg -loglevel error -y -i $TMP/s%d.png -vf tile=6x2 $TMP/S.png; ffmpeg -loglevel error -y -i $TMP/t%d.png -vf tile=6x2 $TMP/T.png
ffmpeg -loglevel error -y -i $TMP/S.png -i $TMP/T.png -filter_complex vstack $O; rm -rf $TMP
