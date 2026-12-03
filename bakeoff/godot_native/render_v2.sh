#!/usr/bin/env bash
# Act-3 VERSE 2 (94.2333-107.15) native Godot render (engine/checkpoints/native_verse2_world.md): one Godot run per oracle export
# (bakeoff/drop_oracle/world_v2a = 94.2333-100.9667 Room 2, world_v2b = 101.0-107.15 Room B), joined into the verse-2 frame index
# out/<tag>/v2/f%04d.png (+ m%04d hero masks), k = round((t - 94.2) * 30): world_v2a idx i -> k = i + 1, world_v2b idx i -> k = i + 204.
# k0 (94.2) is the dance.s1 video insert (not rendered here).   render_v2.sh <tag> [native_main args for all parts]
#   V2_PARTS="world_v2a:a:b world_v2b:a:b"   exports + export frame ranges (b exclusive; default all = 0:203 + 0:185)
#   NATIVE=...  as render_clip.sh (default "--native all --bhv native")
# Maps per export (tools/v2_maps.sh <W>): --oracle_map out/oracle_map_<W>.json --native_map out/native_map_<W>.json[,out/native_map_<W>_fx.json]
# Each Godot run takes the GPU lock itself (never wrap this script in flock). Output also out/<tag>/v2.mp4 (+ song) when the index is complete.
set -e; cd "$(dirname "$0")"; TAG=$1; shift
NATIVE=${NATIVE-"--native all --bhv native"}
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
GARGS=$(python3 -c "import json,sys;print(json.load(open('look/presets_v7_snapshot.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v8}")
PARTS=${V2_PARTS:-"world_v2a:0:203 world_v2b:0:185"}
mkdir -p out/$TAG/v2; T0=$(date +%s)
for P in $PARTS; do
  W=${P%%:*}; R=${P#*:}; D0=${R%%:*}; D1=${R##*:}
  MAPS="--oracle_map out/oracle_map_$W.json --native_map out/native_map_$W.json$([ -f out/native_map_${W}_fx.json ] && echo ,out/native_map_${W}_fx.json)"
  OFF=$(python3 -c "import json;print(round(json.load(open('../drop_oracle/$W/tracks.json'))['t'][0]*30 - 94.2*30))")
  OD=out/${TAG}_$W; mkdir -p $OD
  flock /tmp/vibesong-gpu.lock $G --position 7680,2160 --path . --fixed-fps 240 -- --cam show --out $OD --frames $D0:$D1 \
    --world ../drop_oracle/$W $MAPS $NATIVE "$@" $GARGS > $OD/render_show.log 2>&1
  for k in $(seq $D0 $((D1 - 1))); do f=$(printf "%04d" $k); g=$(printf "%04d" $((OFF + k))); ln -f $OD/show/f$f.png out/$TAG/v2/f$g.png; ln -f $OD/show/m$f.png out/$TAG/v2/m$g.png; done
  echo "$TAG part $W frames $D0:$D1 -> v2 k $((OFF + D0))-$((OFF + D1 - 1)) ($(grep -c -iE "SCRIPT ERROR|SHADER ERROR" $OD/render_show.log || true) script/shader errors)"
done
echo "$TAG v2 godot $(( $(date +%s) - T0 )) s"
N=$(ls out/$TAG/v2/f*.png | wc -l)
if [ "$N" -ge 388 ]; then
  ffmpeg -loglevel error -y -framerate 30 -start_number 1 -i out/$TAG/v2/f%04d.png -ss 94.2333 -t $(python3 -c "print(388 / 30)") -i "$SONG" -map 0:v -map 1:a -frames:v 388 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest out/$TAG/v2.mp4
  echo "$TAG -> out/$TAG/v2.mp4 (k 1-388 = 94.2333-107.1333)"
fi
