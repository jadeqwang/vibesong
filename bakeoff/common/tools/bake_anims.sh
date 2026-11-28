#!/usr/bin/env bash
# Bake the bake-off clips for every hero whose character glb exists (or CHAR_<hero>=path override, e.g. the stand-in).
#   bakeoff/common/tools/bake_anims.sh [hero ...]        (default: jade max charlie)
# Per hero: anim/<hero>_<clip>.glb (take time, 24 fps, full composite) + anim/<hero>_<clip>_song.glb (song 81.4-86.6 at 60 fps,
# t=0 <-> 81.4, r15 timemap + Jade's ballistic jump plan) + .report.json each; contact sheets in _work/retarget/sheets/.
set -e
cd "$(dirname "$0")/../../.."
B=${BLENDER:-$HOME/opt/blender-4.5.17-linux-x64/blender}; R=bakeoff/common/tools/retarget.py; A=bakeoff/common/anim; WS=bakeoff/common/_work/retarget/sheets
python3 bakeoff/common/tools/timemap.py >/dev/null
mkdir -p $A $WS
for h in ${@:-jade max charlie}; do
  case $h in jade) clip=jade_walkjump;; max) clip=max_walkstrum;; charlie) clip=charlie_walkstrum;; esac
  var=CHAR_$h; C=${!var:-bakeoff/common/characters/$h.glb}; OUTD=${OUTDIR:-$A}
  [ -f "$C" ] || { echo "skip $h: no $C"; continue; }
  $B -b --python $R -- --char $C --take engine/out/dev/walk_mix/takes/$h.json --clip $clip --out $OUTD/$clip.glb 2>&1 | grep -E "^RETARGET|Error|Traceback" | cut -c1-240
  FR=$(python3 -c "print(','.join(str(round((t-81.4)*60)) for t in [82.0,82.4,82.8,83.2,83.6,83.8,83.95,84.15,84.35,84.5,84.8,85.1,85.4,85.8,86.2,86.6]))")
  $B -b --python $R -- --char $C --take engine/out/dev/walk_mix/takes/$h.json --clip ${clip}_song --timemap $A/timemap_$h.json --song \
     --out $OUTD/${clip}_song.glb --render $WS/$h --frames $FR --res 180 2>&1 | grep -E "^RETARGET|Error|Traceback" | cut -c1-240
  (cd $WS/$h && montage ${clip}_song_*_side.png -tile 16x1 -geometry +1+1 ../${h}_song_side.png && montage ${clip}_song_*_front.png -tile 16x1 -geometry +1+1 ../${h}_song_front.png)
done
