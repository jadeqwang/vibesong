#!/bin/bash
# publish_media.sh RENDER_DIR [ANIM_DIR]
# Fills docs/pages/jade_char_mh_local/media/ for the r12 Jade review page. Idempotent: re-run after every render.
#   RENDER_DIR  Godot stills (png): face_front face_q34 face_side expr_sing expr_sing_front expr_smile expr_blink
#               vis_A vis_I vis_U vis_E vis_O body_front body_q34 body_side body_back,
#               and frame sequences turn_face_000..071.png, turn_body_000..071.png
#   ANIM_DIR    default work/jade_r12/animtest/out: elated_full elated_head dance_full dance_head (.mp4)
# Convention (same as the other pages): jpg are plain files (tracked by git); mp4 are gitignored (*.mp4), and clips
# that already exist elsewhere are hard links, not copies. Missing inputs are skipped with a warning, never fatal.
# Old outputs are left in place when their input is missing (the warning says so).
# NEVER add real photos here (jade_src/photos, Sheet_*.jpg, inputs/rna_band*.png).
set -u
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
[ $# -ge 1 ] || { echo "usage: $0 RENDER_DIR [ANIM_DIR]" >&2; exit 2; }
R=$(realpath -m "$1"); A=$(realpath -m "${2:-$ROOT/work/jade_r12/animtest/out}")
M="$ROOT/docs/pages/jade_char_mh_local/media"; mkdir -p "$M"
FF="ffmpeg -y -loglevel error -nostdin"
nwarn=0; nok=0
warn(){ echo "WARN: $*" >&2; nwarn=$((nwarn+1)); }
ok(){ nok=$((nok+1)); }
stale(){ [ -e "$M/$1" ] && echo " (an older media/$1 is still there)"; }

# still png/jpg -> high-quality jpg. args: SRC OUTNAME [ffmpeg video filter]
jpg(){ local src=$1 out=$2 vf=${3:-}
  if [ ! -f "$src" ]; then warn "missing $src -> $out skipped$(stale "$out")"; return; fi
  if $FF -i "$src" ${vf:+-vf "$vf"} -frames:v 1 -update 1 -q:v 2 -pix_fmt yuvj444p "$M/$out.tmp.jpg" && mv -f "$M/$out.tmp.jpg" "$M/$out"; then ok
  else rm -f "$M/$out.tmp.jpg"; warn "ffmpeg failed on $src"; fi; }

# frame sequence -> looping mp4. args: PREFIX (e.g. turn_face)
seq_mp4(){ local p=$1 n
  n=$(ls "$R"/${p}_[0-9][0-9][0-9].png 2>/dev/null | wc -l)
  if [ "$n" -eq 0 ]; then warn "missing $R/${p}_000.png.. -> $p.mp4 skipped$(stale "$p.mp4")"; return; fi
  [ "$n" -eq 72 ] || warn "$p: $n frames found, 72 expected (built anyway)"
  # every frame a short GOP + faststart so the browser loop restarts cleanly; even dimensions for yuv420p
  if $FF -framerate 24 -start_number 0 -i "$R/${p}_%03d.png" -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" -c:v libx264 -crf 18 -preset slow \
       -pix_fmt yuv420p -g 12 -movflags +faststart -an -f mp4 "$M/$p.tmp" && mv -f "$M/$p.tmp" "$M/$p.mp4"; then ok
  else rm -f "$M/$p.tmp"; warn "ffmpeg failed on $p sequence"; fi; }

# existing clip -> hard link (copy if on another filesystem). args: SRC OUTNAME
link(){ local src=$1 out=$2
  if [ ! -f "$src" ]; then warn "missing $src -> $out skipped$(stale "$out")"; return; fi
  [ "$src" -ef "$M/$out" ] && { ok; return; }
  ln -f "$src" "$M/$out" 2>/dev/null || cp -f "$src" "$M/$out" || { warn "could not place $out"; return; }; ok; }

echo "renders: $R"; echo "anim:    $A"; echo "media:   $M"

# --- Godot stills (faces stay 960 px, bodies 720x1080, visemes 540) ---
for n in face_front face_q34 face_side expr_sing expr_sing_front expr_smile expr_blink \
         vis_A vis_I vis_U vis_E vis_O body_front body_q34 body_side body_back; do jpg "$R/$n.png" "$n.jpg"; done

# hair card: head-and-hair crop of the back view (body_back is 720x1080; skipped if the size differs)
if [ -f "$R/body_back.png" ] && [ "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$R/body_back.png")" != "720,1080" ]; then
  warn "body_back.png is not 720x1080 -> hair_back.jpg crop skipped$(stale hair_back.jpg)"
else jpg "$R/body_back.png" hair_back.jpg "crop=440:440:140:90"; fi

# --- viseme strip A I U E O (needs all five) ---
miss=""; for v in A I U E O; do [ -f "$R/vis_$v.png" ] || miss="$miss vis_$v"; done
if [ -n "$miss" ]; then warn "viseme strip skipped, missing:$miss$(stale vis_strip.jpg)"
else if $FF -i "$R/vis_A.png" -i "$R/vis_I.png" -i "$R/vis_U.png" -i "$R/vis_E.png" -i "$R/vis_O.png" \
       -filter_complex "[0]scale=540:540[a];[1]scale=540:540[b];[2]scale=540:540[c];[3]scale=540:540[d];[4]scale=540:540[e];[a][b][c][d][e]hstack=inputs=5" \
       -frames:v 1 -update 1 -q:v 2 -pix_fmt yuvj444p "$M/vis_strip.tmp.jpg" && mv -f "$M/vis_strip.tmp.jpg" "$M/vis_strip.jpg"; then ok
     else rm -f "$M/vis_strip.tmp.jpg"; warn "viseme strip ffmpeg failed"; fi; fi

# --- turntables ---
seq_mp4 turn_face; seq_mp4 turn_body

# --- animation test clips (r13 retarget, if made) ---
for n in elated_full elated_head dance_full dance_head; do [ -f "$ROOT/work/jade_r13_mh/animtest/out/$n.mp4" ] && link "$ROOT/work/jade_r13_mh/animtest/out/$n.mp4" "$n.mp4"; done
# --- r12 04b renders for the side-by-side (same cameras) ---
for n in face_front face_q34 face_side expr_smile expr_sing expr_blink body_front body_q34 body_back; do jpg "$ROOT/docs/pages/jade_char_local/media/$n.jpg" "r12_$n.jpg"; done
[ -f "$R/sheet.jpg" ] && jpg "$R/sheet.jpg" sheet.jpg

# --- references (drawings and concept art only; no real photos) ---
REF="$ROOT/work/jade_r12/ref"; V11="$ROOT/assets/sheets/v11"
jpg "$ROOT/inputs/jade_anime.png"      ref_anime.jpg
jpg "$REF/anime_face_front.png"        ref_anime_face_front.jpg
jpg "$REF/anime_face_34.png"           ref_anime_face_q34.jpg
jpg "$REF/anime_face_side.png"         ref_anime_face_side.jpg
jpg "$REF/h2_faces.png"                ref_h2_faces.jpg
jpg "$REF/h2_face_chart.png"           ref_h2_face_front.jpg
jpg "$REF/h2_face_battle.png"          ref_h2_face_q34.jpg
jpg "$REF/h2_face_bugs.png"            ref_h2_face_down.jpg
jpg "$V11/paper_jade_turnaround_v11.png" ref_pencil_turn.jpg "scale=1600:-2:flags=lanczos"
jpg "$V11/paper_expr_jade_v11.png"       ref_pencil_expr.jpg "scale=1600:-2:flags=lanczos"
jpg "$V11/paper_expr_jade_v11.png"       ref_pencil_face_front.jpg "crop=750:750:125:12"
jpg "$V11/paper_expr_jade_v11.png"       ref_pencil_face_q34.jpg   "crop=750:750:1050:12"
jpg "$V11/paper_jade_turnaround_v11.png" ref_pencil_face_side.jpg  "crop=400:400:1462:37,scale=750:750:flags=lanczos"
jpg "$ROOT/docs/pages/face_quality_local/media/r4_close_r4paint.jpg" ref_r4_rejected.jpg "scale=1600:-2:flags=lanczos"

echo "done: $nok written, $nwarn warnings. Page: $ROOT/docs/pages/jade_char_mh_local/index.html"
exit 0
