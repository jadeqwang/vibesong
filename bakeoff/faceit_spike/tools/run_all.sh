#!/bin/sh
# Faceit headless spike, CPU only, ~15 s total. Run from bakeoff/faceit_spike/.
set -e
B=/home/jade/opt/blender-4.5.17-linux-x64/blender; O=$PWD/out; mkdir -p $O/models
[ -f $O/models/face_landmarker.task ] || curl -sSLo $O/models/face_landmarker.task https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task
$B -b --offline-mode -P tools/s01_head.py -- $O/s01_head.blend
$B -b $O/s01_head.blend -P tools/s02_front.py -- $O
uv run -q --no-project --with mediapipe python -I tools/s03_mp.py $O/front.png $O/models/face_landmarker.task $O/mp_front.json
$B -b $O/s01_head.blend -P tools/s04_faceit.py -- $O
rm -rf $O/sheet; $B -b $O/s04_baked.blend -P tools/s05_sheet.py -- $O
uv run -q --no-project --with pillow python -I tools/s06_tile.py $O/sheet $O/contact_sheet.jpg 7
