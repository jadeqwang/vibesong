#!/usr/bin/env bash
# verse-2 review assembly (engine/checkpoints/native_verse2.md): Godot frames out/<tag>/v2/f0001..f0388 (t = 94.2 + k/30, 960x540, from
# render_v2.sh) + k0 (94.2 = the last dance.s1 video-insert frame, from the master) -> the engine overlay layer (subtitle bar + 绽, OVL unit,
# tools/v2_overlay_comp.py) on top -> 540p mp4 with the song + a master | Godot side by side (1920x540).
#   tools/v2_assemble.sh <tag>     (needs out/v2/master/f0001..f0389.png and out/v2/ovl)
set -e; cd "$(dirname "$0")/.."; TAG=$1; N=389
PY=/home/jade/Documents/vibesong/.venv/bin/python
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
RAW=out/$TAG/v2raw; D=out/$TAG/v2final; mkdir -p $RAW $D out/$TAG/review
ffmpeg -loglevel error -y -i out/v2/master/f0001.png -vf scale=960:540:flags=area $RAW/f0000.png
for k in $(seq 1 $((N - 1))); do f=$(printf "%04d" $k); ln -f out/$TAG/v2/f$f.png $RAW/f$f.png; done
$PY tools/v2_overlay_comp.py $RAW $D --first 0 --t0 94.2 --link
G=out/$TAG/review/${TAG}_godot_94.200-107.133_540p.mp4; S=out/$TAG/review/${TAG}_master_vs_godot_94.200-107.133.mp4
ffmpeg -loglevel error -y -framerate 30 -i $D/f%04d.png -ss 94.2 -t 12.9667 -i "$SONG" -map 0:v -map 1:a -frames:v $N -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $G
ffmpeg -loglevel error -y -framerate 30 -start_number 1 -i out/v2/master/f%04d.png -framerate 30 -i $D/f%04d.png -ss 94.2 -t 12.9667 -i "$SONG" \
  -filter_complex "[0:v]scale=960:540:flags=area,drawtext=text='master v4.8b':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[a];[1:v]scale=960:540:flags=area,drawtext=text='Godot $TAG':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[b];[a][b]hstack=2[v]" \
  -map "[v]" -map 2:a -frames:v $N -fps_mode cfr -r 30 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $S
for f in $G $S; do echo "$f $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $f) frames"; done
