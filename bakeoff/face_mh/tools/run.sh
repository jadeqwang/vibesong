#!/bin/sh
# MakeHuman-base head shaped to a character. Usage (from bakeoff/face_mh): tools/run.sh CFG.json [from_step]
# Steps: 1 MH head  2 front renders + MediaPipe  3 fit  4 assemble (eyes, UV, bake)  5 review stills  6 faceit  7 expression sheet
# The whole run holds the shared GPU lock (one queue wait): if [ -z "$FACE_MH_LOCKED" ] it re-execs itself under flock.
# Outputs in out/<name>/. Optional 3rd arg = last step.
set -e
if [ -z "$FACE_MH_LOCKED" ]; then FACE_MH_LOCKED=1 exec flock /tmp/vibesong-gpu.lock "$0" "$@"; fi
TO=${3:-99}
CFG=$(realpath "$1"); FROM=${2:-1}
B=/home/jade/opt/blender-4.5.17-linux-x64/blender; PY=/home/jade/Documents/vibesong/.venv/bin/python
T=$(dirname $(realpath $0)); NAME=$($PY -c "import json,sys;print(json.load(open(sys.argv[1]))['name'])" $CFG)
O=$PWD/out/$NAME; mkdir -p $O
MODEL=/home/jade/Documents/vibesong/bakeoff/faceit_spike/out/models/face_landmarker.task
CF=$($PY -c "import json,sys;c=json.load(open(sys.argv[1]))['char_front'];print(c[0],c[1],c[2])" $CFG)
GLB=$($PY -c "import json,sys;print(json.load(open(sys.argv[1]))['src_glb'])" $CFG)
BL() { $B "$@" 2>&1 | grep -E "^(INFO|EYES|SAVED|STEP|DUMP|APPLY|MISSING|SKIP)|Error|Traceback|error:" || true; }
MP() { uv run -q --no-project --with mediapipe --with pillow python -I $T/mp_detect.py "$@" 2>/dev/null | grep -v '^INFO' ; }
[ $FROM -le 1 ] && [ $TO -ge 1 ] && BL -b --offline-mode -P $T/s01_mh_head.py -- $CFG $O/s01_mh.blend
if [ $FROM -le 2 ] && [ $TO -ge 2 ]; then
  BL -b $O/s01_mh.blend -P $T/s02_front.py -- mh $O
  BL -b --offline-mode -P $T/s02_front.py -- glb $O $GLB $CF
  mv $O/front_glb.png $O/front_char.png; mv $O/front_glb_cam.json $O/front_char_cam.json
  MP $O/front_mh.png $MODEL $O/mp_mh.json $O/mp_mh_dbg.png
  MP $O/front_char.png $MODEL $O/mp_char_raw.json
  $PY $T/eye_refine.py $O/front_char.png $O/mp_char_raw.json $O/mp_char.json
  $PY $T/mp_draw.py $O/front_char.png $O/mp_char.json $O/mp_char_dbg.png
  $PY $T/mp_draw.py $O/front_mh.png $O/mp_mh.json $O/mp_mh_dbg.png
  BL -b $O/s01_mh.blend -P $T/bl_dump.py -- $O Head Eyes Teeth Tongue
fi
[ $FROM -le 3 ] && [ $TO -ge 3 ] && $PY $T/s03_fit.py $CFG $O
if [ $FROM -le 4 ] && [ $TO -ge 4 ]; then
  BL -b $O/s01_mh.blend -P $T/s04_assemble.py -- $CFG $O $O/s04_head.blend
  $PY $T/texclean.py $O/tex $CFG
fi
if [ $FROM -le 5 ] && [ $TO -ge 5 ]; then
  BL -b $O/s04_head.blend -P $T/s05_review.py -- $CFG $O/review fit ${REVIEW:-ctx,alone,old,wire}
  for t in ctx old; do [ -d $O/review/turn_$t ] && ffmpeg -loglevel error -y -framerate 16 -i $O/review/turn_$t/%03d.png -c:v libx264 -pix_fmt yuv420p -crf 20 $O/review/turn_$t.mp4; done
fi
[ $FROM -le 6 ] && [ $TO -ge 6 ] && BL -b $O/s04_head.blend -P $T/s06_faceit.py -- $O
if [ $FROM -le 7 ] && [ $TO -ge 7 ]; then
  rm -rf $O/sheet; BL -b $O/s06_baked.blend -P $T/s07_sheet.py -- $CFG $O/sheet
  $PY $T/tile.py $O/expr_sheet.jpg 4 $O/sheet/*.png
fi
echo DONE
