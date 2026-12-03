#!/usr/bin/env bash
# BATTLE review assembly (engine/checkpoints/native_battle.md; OVL unit, copy of st_assemble.sh). Index s: t = 107.1333 + s/30
# (s = round(t*30) - 3214). Window s160-s356 = 112.4667-119.0 (s357 = the PAINT FLOOD cut, out of scope). No card inserts: every frame is Godot.
#   Godot frames out/<tag>/bt/f%04d.png (960x540, from render_bt.sh) for s160-s356
#   + the engine overlay layer out/bt/ovl (OVL unit: subtitle bar, BUG -> FEATURE tags, the GUARD flash s303) via v2_overlay_comp.py --battle
#   -> out/<tag>/btfinal/f%04d.png and in out/<tag>/review/:
#      <tag>_godot_112.467-119.000_540p.mp4            Godot + overlay, with the song
#      <tag>_master_vs_godot_112.467-119.000.mp4       master v4.8b | Godot side by side (1920x540), from out/bt/master
#      engine_112.467-119.000_540p.mp4                  master-only reference
#      <tag>_godot_107.167-119.000_540p.mp4            continuity: stage out/<sttag>/stfinal (s1-s159) + this battle (if present)
#   tools/bt_assemble.sh <tag> [sttag=st1]
set -e; cd "$(dirname "$0")/.."; TAG=$1; STTAG=${2:-st1}
[ -n "$TAG" ] || { echo "usage: tools/bt_assemble.sh <tag> [sttag]"; exit 1; }
PY=/home/jade/Documents/vibesong/.venv/bin/python
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
S0=160; S1=356; N=$((S1 - S0 + 1)); T0=112.46667; DUR=$(python3 -c "print($N/30)")
RAW=out/$TAG/btraw; D=out/$TAG/btfinal; R=out/$TAG/review; mkdir -p $RAW $D $R
rm -f $RAW/*.png $D/*.png
for s in $(seq $S0 $S1); do f=$(printf "%04d" $s)
  [ -f out/$TAG/bt/f$f.png ] || { echo "missing Godot frame s$s (out/$TAG/bt/f$f.png)"; exit 1; }
  ln -f out/$TAG/bt/f$f.png $RAW/f$f.png
done
$PY tools/v2_overlay_comp.py $RAW $D --battle --t0 $T0 --fmt f%04d.png --first $S0 --link
G=$R/${TAG}_godot_112.467-119.000_540p.mp4; S=$R/${TAG}_master_vs_godot_112.467-119.000.mp4
ffmpeg -loglevel error -y -framerate 30 -start_number $S0 -i $D/f%04d.png -ss $T0 -t $DUR -i "$SONG" -map 0:v -map 1:a -frames:v $N -vf scale=960:540:flags=area -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $G
ffmpeg -loglevel error -y -framerate 30 -start_number $S0 -i out/bt/master/s%04d.png -framerate 30 -start_number $S0 -i $D/f%04d.png -ss $T0 -t $DUR -i "$SONG" \
  -filter_complex "[0:v]scale=960:540:flags=area,drawtext=text='master v4.8b':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[a];[1:v]scale=960:540:flags=area,drawtext=text='Godot $TAG':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[b];[a][b]hstack=2[v]" \
  -map "[v]" -map 2:a -frames:v $N -fps_mode cfr -r 30 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $S
M=$R/engine_112.467-119.000_540p.mp4
ffmpeg -loglevel error -y -framerate 30 -start_number $S0 -i out/bt/master/s%04d.png -ss $T0 -t $DUR -i "$SONG" -map 0:v -map 1:a -frames:v $N -vf scale=960:540:flags=area -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $M
# continuity: stage s1-s159 (107.1667-112.4333, already overlaid) + battle s160-s356
if [ -d out/$STTAG/stfinal ]; then
  C=out/$TAG/btcont; mkdir -p $C; rm -f $C/*.png; n=0
  for s in $(seq 1 159); do ln -f out/$STTAG/stfinal/$(printf "f%04d" $s).png $C/$(printf "c%04d" $n).png; n=$((n+1)); done
  for s in $(seq $S0 $S1); do ln -f $D/$(printf "f%04d" $s).png $C/$(printf "c%04d" $n).png; n=$((n+1)); done
  ffmpeg -loglevel error -y -framerate 30 -i $C/c%04d.png -ss 107.16667 -t $(python3 -c "print($n/30)") -i "$SONG" -map 0:v -map 1:a -frames:v $n -vf scale=960:540:flags=area -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $R/${TAG}_godot_107.167-119.000_540p.mp4
else echo "no out/$STTAG/stfinal: continuity clip skipped"; fi
for f in $R/*112.467-119.000*.mp4 $R/*107.167-119.000*.mp4; do [ -f "$f" ] && echo "$f $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$f") frames"; done
