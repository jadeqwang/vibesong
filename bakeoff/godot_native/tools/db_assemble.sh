#!/usr/bin/env bash
# DANCE BATTLE review assembly (out/db/DANCE_BRIEF.md; OVL unit). Index s: t = 107.1333 + s/30 (s = round(t*30) - 3214).
# Window s100-s356 = 110.4667-119.0 (257 frames, 960x540). s357 = the flood (out of scope).
#   tools/db_assemble.sh <tag> [sttag=st2] [v2tag=ms_v2_2]
# Inputs
#   out/<tag>/db/f%04d.png          Godot, normal render (the caterpillar trips 117.72), s100-s356 (render_db.sh)
#   NOTRIP dir (env NOTRIP=..., default out/<tag>_notrip/db, else out/<tag>/db_notrip): the --db_notrip 1 render, needs s336-s356
#                                   (missing -> the normal frames are used and a warning is printed: the edit still runs)
#   out/db/ovl/o%04d.png            the overlay layer by OUTPUT frame (tools/db_ovl_build.py); OVL_REBUILD=1 regenerates it first
#                                   (db_ui.mjs with out/db/cams.json + ANCHORS / ANCHORS_NOTRIP env lists if present, then db_ovl_build.py)
# The REWIND edit (DANCE_BRIEF D; rewind range also in tools/db_ovl_events.json "rewind"):
#   out s100-s329  = normal s100-s329            (s329 = 118.1; the trip at 117.72 = s318)
#   out s330-s335  = normal s327 s325 s323 s321 s319 s317, i.e. 117.70-118.1 run BACKWARDS in 6 frames (118.122-118.32), ending on
#                    the last pre-trip frame; the overlay layer adds the ◀◀ REWIND badge, scanlines and tint on these frames
#   out s336-s356  = no-trip variant s336-s356   (118.333-119.0: they do it again and it lands)
# Outputs (out/<tag>/review/)
#   <tag>_godot_110.467-119.000_540p.mp4            Godot + overlay, with the song
#   <tag>_master_vs_godot_110.467-119.000.mp4        old MENU battle master v4.8b | Godot dance battle (1920x540), reference only
#   engine_110.467-119.000_540p.mp4                  the old master alone
#   <tag>_godot_94.200-119.000_540p.mp4             continuity: verse 2 (<v2tag>/v2final) + stage s1-s99 (<sttag>/stfinal) + this
set -e; cd "$(dirname "$0")/.."; TAG=$1; STTAG=${2:-st2}; V2TAG=${3:-ms_v2_2}
[ -n "$TAG" ] || { echo "usage: tools/db_assemble.sh <tag> [sttag] [v2tag]"; exit 1; }
PY=/home/jade/Documents/vibesong/.venv/bin/python
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
S0=100; S1=356; N=$((S1 - S0 + 1)); T0=110.46667; DUR=$(python3 -c "print($N/30)")
RW0=330; RW1=335; SRC="327 325 323 321 319 317"
NT=${NOTRIP:-out/${TAG}_notrip/db}; [ -d "$NT" ] || NT=out/$TAG/db_notrip
if [ ! -d "$NT" ]; then echo "WARNING: no no-trip variant ($NT): using the normal frames after the rewind"; NT=out/$TAG/db; fi
if [ "${OVL_REBUILD:-0}" = 1 ]; then
  CA=""; [ -f out/db/cams.json ] && CA="--cams out/db/cams.json"
  AN=""; [ -n "$ANCHORS" ] && AN="--anchors $ANCHORS"; [ -n "$ANCHORS_NOTRIP" ] && AN="$AN --anchors-notrip $ANCHORS_NOTRIP"
  node tools/db_ui.mjs out/db/ui $CA $AN && $PY tools/db_ovl_build.py
fi
[ -f out/db/ovl/o0356.png ] || { echo "missing overlay layer out/db/ovl (run tools/db_ovl_build.py or OVL_REBUILD=1)"; exit 1; }
RAW=out/$TAG/dbraw; D=out/$TAG/dbfinal; R=out/$TAG/review; mkdir -p $RAW $D $R
rm -f $RAW/*.png $D/*.png; : > $RAW/edit.txt
src() { [ -f "$1" ] || { echo "missing $1" >&2; exit 1; }; echo "$1"; }
for s in $(seq $S0 $((RW0 - 1))); do f=$(printf "%04d" $s); ln -f "$(src out/$TAG/db/f$f.png)" $RAW/f$f.png; echo "s$s <- normal s$s" >> $RAW/edit.txt; done
s=$RW0; for k in $SRC; do ln -f "$(src out/$TAG/db/f$(printf "%04d" $k).png)" $RAW/f$(printf "%04d" $s).png; echo "s$s <- normal s$k (rewind)" >> $RAW/edit.txt; s=$((s+1)); done
[ $s -eq $((RW1 + 1)) ] || { echo "rewind source list does not fill s$RW0-s$RW1"; exit 1; }
for s in $(seq $((RW1 + 1)) $S1); do f=$(printf "%04d" $s); ln -f "$(src $NT/f$f.png)" $RAW/f$f.png; echo "s$s <- $NT s$s" >> $RAW/edit.txt; done
$PY tools/v2_overlay_comp.py $RAW $D --battle --ovl out/db/ovl --t0 $T0 --fmt f%04d.png --first $S0 --link
# the old master for reference (s100-s159 stage, s160-s356 battle)
MD=out/db/master; mkdir -p $MD
for s in $(seq $S0 $S1); do f=$(printf "%04d" $s); [ -f $MD/s$f.png ] && continue
  if [ $s -lt 160 ]; then ln -f out/st/master/s$f.png $MD/s$f.png; else ln -f out/bt/master/s$f.png $MD/s$f.png; fi; done
G=$R/${TAG}_godot_110.467-119.000_540p.mp4; S=$R/${TAG}_master_vs_godot_110.467-119.000.mp4; M=$R/engine_110.467-119.000_540p.mp4
ffmpeg -loglevel error -y -framerate 30 -start_number $S0 -i $D/f%04d.png -ss $T0 -t $DUR -i "$SONG" -map 0:v -map 1:a -frames:v $N -vf scale=960:540:flags=area -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $G
ffmpeg -loglevel error -y -framerate 30 -start_number $S0 -i $MD/s%04d.png -framerate 30 -start_number $S0 -i $D/f%04d.png -ss $T0 -t $DUR -i "$SONG" \
  -filter_complex "[0:v]scale=960:540:flags=area,drawtext=text='old master v4.8b (menu battle)':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[a];[1:v]scale=960:540:flags=area,drawtext=text='Godot $TAG (dance battle)':x=12:y=10:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5[b];[a][b]hstack=2[v]" \
  -map "[v]" -map 2:a -frames:v $N -fps_mode cfr -r 30 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $S
ffmpeg -loglevel error -y -framerate 30 -start_number $S0 -i $MD/s%04d.png -ss $T0 -t $DUR -i "$SONG" -map 0:v -map 1:a -frames:v $N -vf scale=960:540:flags=area -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $M
# continuity: verse 2 k0-k388 (94.2-107.1333) + stage s1-s99 (107.1667-110.4333) + dance s100-s356
if [ -d out/$V2TAG/v2final ] && [ -d out/$STTAG/stfinal ]; then
  C=out/$TAG/dbcont; mkdir -p $C; rm -f $C/*.png; n=0
  for k in $(seq 0 388); do ln -f out/$V2TAG/v2final/$(printf "f%04d" $k).png $C/$(printf "c%04d" $n).png; n=$((n+1)); done
  for s in $(seq 1 99); do ln -f out/$STTAG/stfinal/$(printf "f%04d" $s).png $C/$(printf "c%04d" $n).png; n=$((n+1)); done
  for s in $(seq $S0 $S1); do ln -f $D/$(printf "f%04d" $s).png $C/$(printf "c%04d" $n).png; n=$((n+1)); done
  ffmpeg -loglevel error -y -framerate 30 -i $C/c%04d.png -ss 94.2 -t $(python3 -c "print($n/30)") -i "$SONG" -map 0:v -map 1:a -frames:v $n -vf scale=960:540:flags=area -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac $R/${TAG}_godot_94.200-119.000_540p.mp4
else echo "continuity clip skipped (need out/$V2TAG/v2final and out/$STTAG/stfinal)"; fi
for f in $G $S $M $R/${TAG}_godot_94.200-119.000_540p.mp4; do [ -f "$f" ] && echo "$f $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$f") frames"; done
