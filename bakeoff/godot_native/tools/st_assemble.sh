#!/usr/bin/env bash
# STAGE review assembly (engine/checkpoints/native_stage.md). Stage index s: t = 107.1333 + s/30 (s = round(t*30) - 3214).
#   Godot frames out/<tag>/st/f%04d.png (960x540, from render_st.sh) for s1-s2 + s75-s159; s3-s74 = CARD 05 (full-frame paper video)
#   taken from the master (out/st/master/s%04d.png); the engine overlay layer (out/st/ovl, OVL unit) on the Godot frames;
#   -> 540p mp4 with the song (s1-s159 = 107.1667-112.4333) + master | Godot side by side (1920x540)
#   + a continuity clip verse 2 + stage (94.2-112.4333) from out/<v2tag>/v2final + this.
#   tools/st_assemble.sh <tag> [v2tag]
set -e; cd "$(dirname "$0")/.."; TAG=$1; V2TAG=${2:-v2f3}
PY=/home/jade/Documents/vibesong/.venv/bin/python
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
RAW=out/$TAG/straw; D=out/$TAG/stfinal; R=out/$TAG/review; mkdir -p $RAW $D $R
rm -f $RAW/*.png $D/*.png
for s in $(seq 1 159); do f=$(printf "%04d" $s)
  if [ $s -ge 3 ] && [ $s -le 74 ]; then
    [ -f out/st/master540/s$f.png ] || { mkdir -p out/st/master540; ffmpeg -loglevel error -y -i out/st/master/s$f.png -vf scale=960:540:flags=area out/st/master540/s$f.png; }
    ln -f out/st/master540/s$f.png $RAW/f$f.png
  else
    [ -f out/$TAG/st/f$f.png ] || { echo "missing Godot frame s$s"; exit 1; }
    ln -f out/$TAG/st/f$f.png $RAW/f$f.png
  fi
done
# overlay only on Godot frames (the card frames already carry the master's own subtitle)
$PY tools/v2_overlay_comp.py $RAW $D --stage --t0 107.1667 --fmt f%04d.png --first 1 --link   # card frames s3-s74 have no layer file: copied
N=159; T0=107.16667; DUR=$(python3 -c "print($N/30)")
G=$R/${TAG}_godot_107.167-112.433_540p.mp4; S=$R/${TAG}_master_vs_godot_107.167-112.433.mp4
ffmpeg -loglevel error -y -framerate 30 -start_number 1 -i $D/f%04d.png -ss $T0 -t $DUR -i "$SONG" -map 0:v -map 1:a -frames:v $N -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $G
ffmpeg -loglevel error -y -framerate 30 -start_number 1 -i out/st/master/s%04d.png -framerate 30 -start_number 1 -i $D/f%04d.png -ss $T0 -t $DUR -i "$SONG" \
  -filter_complex "[0:v]scale=960:540:flags=area,drawtext=text='master v4.8b':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[a];[1:v]scale=960:540:flags=area,drawtext=text='Godot $TAG':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[b];[a][b]hstack=2[v]" \
  -map "[v]" -map 2:a -frames:v $N -fps_mode cfr -r 30 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $S
# master-only reference clip for the page
M=$R/engine_107.167-112.433_540p.mp4
ffmpeg -loglevel error -y -framerate 30 -start_number 1 -i out/st/master/s%04d.png -ss $T0 -t $DUR -i "$SONG" -map 0:v -map 1:a -frames:v $N -vf scale=960:540:flags=area -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $M
# continuity: verse 2 (k0-k388 = 94.2-107.1333) + stage s1-s159
if [ -d out/$V2TAG/v2final ]; then
  C=out/$TAG/cont; mkdir -p $C; rm -f $C/*.png; n=0
  for k in $(seq 0 388); do ln -f out/$V2TAG/v2final/$(printf "f%04d" $k).png $C/$(printf "c%04d" $n).png; n=$((n+1)); done
  for s in $(seq 1 159); do ln -f $D/$(printf "f%04d" $s).png $C/$(printf "c%04d" $n).png; n=$((n+1)); done
  ffmpeg -loglevel error -y -framerate 30 -i $C/c%04d.png -ss 94.2 -t $(python3 -c "print($n/30)") -i "$SONG" -map 0:v -map 1:a -frames:v $n -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $R/${TAG}_godot_94.200-112.433_540p.mp4
fi
for f in $R/*.mp4; do echo "$f $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $f) frames"; done
