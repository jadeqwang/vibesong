#!/usr/bin/env bash
# drop3 review assembly (engine/checkpoints/native_drop_a2.md): Godot act3 PNGs 81.4 -> 92.967 (k 0-347) + the dance.s1 video insert
# frames 93.0 -> 94.2 (k 348-384, full frame, taken from the master: the insert is a video, identical in both) -> 540p mp4 with the song,
# and a master | Godot side by side (1920x540).
#   tools/drop3_assemble.sh <tag>     (needs out/<tag>/act3/f0000..f0347.png and out/drop3/master/f0001..f0385.png)
set -e; cd "$(dirname "$0")/.."; TAG=$1; N=385; KI=348
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
D=out/$TAG/final; mkdir -p $D out/$TAG/review
for k in $(seq 0 $((N - 1))); do f=$(printf "%04d" $k); m=$(printf "%04d" $((k + 1)))
  if [ $k -lt $KI ]; then ln -f out/$TAG/act3/f$f.png $D/f$f.png
  else ffmpeg -loglevel error -y -i out/drop3/master/f$m.png -vf scale=960:540:flags=area $D/f$f.png; fi; done
G=out/$TAG/review/${TAG}_godot_81.400-94.204_540p.mp4; S=out/$TAG/review/${TAG}_master_vs_godot_81.400-94.204.mp4
ffmpeg -loglevel error -y -framerate 30 -i $D/f%04d.png -ss 81.4 -t 12.8334 -i "$SONG" -map 0:v -map 1:a -frames:v $N -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $G
ffmpeg -loglevel error -y -framerate 30 -start_number 1 -i out/drop3/master/f%04d.png -framerate 30 -i $D/f%04d.png -ss 81.4 -t 12.8334 -i "$SONG" \
  -filter_complex "[0:v]scale=960:540:flags=area,drawtext=text='master v4.8b':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[a];[1:v]scale=960:540:flags=area,drawtext=text='Godot $TAG':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[b];[a][b]hstack=2[v]" \
  -map "[v]" -map 2:a -frames:v $N -fps_mode cfr -r 30 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $S
for f in $G $S; do echo "$f $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $f) frames"; done
