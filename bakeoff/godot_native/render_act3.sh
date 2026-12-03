#!/usr/bin/env bash
# Act-3 clip past 86.385 (engine/checkpoints/native_drop_a1.md, native_drop_a2_world.md): the first half 81.4-86.367 (render_clip.sh,
# world ../godot_look/world) + act3.drop from 86.4 in PARTS, each from its own oracle export (native world + behaviour where ported, oracle
# fallback elsewhere), joined into one PNG sequence + mp4 with the song (frame k = 81.4 + k/30):   render_act3.sh <tag> [native_main args for all parts]
#   REUSE=<tag>     take the first half from an existing render (out/<tag>/show/f0000-0149.png, hard links) instead of re-rendering
#   DROP_PARTS="world:a:b world_a2:a:b ..."   drop exports (bakeoff/drop_oracle/<name>) and their frame ranges (export frame idx, b exclusive)
#                   default "world:0:50 world_a2:0:148" = 86.4-88.033 (A1 + A1F) + 88.067-92.967 (A2-A4); world_a2:0:185 runs on to 94.2
#                   (A5: from 93.0 the final picture is the dance.s1 video insert; the export has no 3D frames there, Godot renders the
#                   native camera / Room A anyway)
#   DROP_FRAMES=a:b old form = "world:a:b" only (kept)
#   NATIVE=...      as render_clip.sh (default "--native all --bhv native")
# Each Godot run takes the GPU lock itself (never wrap this script in flock). Output: out/<tag>/act3/f%04d.png (+ m%04d masks), act3.mp4.
set -e; cd "$(dirname "$0")"; TAG=$1; shift
NATIVE=${NATIVE-"--native all --bhv native"}
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
GARGS=$(python3 -c "import json,sys;print(json.load(open('look/presets_v7_snapshot.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v8}")
if [ -n "$DROP_FRAMES" ]; then PARTS="world:$DROP_FRAMES"; else PARTS=${DROP_PARTS:-"world:0:50 world_a2:0:148"}; fi
mkdir -p out/$TAG out/$TAG/act3; T0=$(date +%s)
if [ -n "$REUSE" ]; then
  for k in $(seq 0 149); do f=$(printf "%04d" $k); ln -f out/$REUSE/show/f$f.png out/$TAG/act3/f$f.png; [ -f out/$REUSE/show/m$f.png ] && ln -f out/$REUSE/show/m$f.png out/$TAG/act3/m$f.png; done
  echo "$TAG first half from $REUSE"
else
  ./render_clip.sh $TAG "$@"
  for k in $(seq 0 149); do f=$(printf "%04d" $k); ln -f out/$TAG/show/f$f.png out/$TAG/act3/f$f.png; ln -f out/$TAG/show/m$f.png out/$TAG/act3/m$f.png; done
fi
N=150
for P in $PARTS; do
  W=${P%%:*}; R=${P#*:}; D0=${R%%:*}; D1=${R##*:}
  # per-export index maps: first-half native objects (oracle field) and half-2 native objects (rooma / k8ground) into this export
  case $W in
    world)    MAPS="--oracle_map out/oracle_map_drop.json" ;;
    world_a2) MAPS="--oracle_map out/oracle_map_a2.json --native_map out/native_map_a2.json$([ -f out/native_map_a2_fx.json ] && echo ,out/native_map_a2_fx.json)" ;;   # (+ FX unit dropfx map)
    *)        MAPS="--oracle_map out/oracle_map_$W.json --native_map out/native_map_$W.json$([ -f out/native_map_${W}_fx.json ] && echo ,out/native_map_${W}_fx.json)" ;;   # (v2fx) + the FX unit map (tools/v2fx_map.py)
  esac
  OFF=$(python3 -c "import json;print(round(json.load(open('../drop_oracle/$W/tracks.json'))['t'][0]*30 - 81.4*30))")
  OD=out/${TAG}_$W; [ $W = world ] && OD=out/${TAG}_drop   # (the A1 part keeps its old folder name)
  mkdir -p $OD
  flock /tmp/vibesong-gpu.lock $G --position 7680,2160 --path . --fixed-fps 240 -- --cam show --out $OD --frames $D0:$D1 \
    --world ../drop_oracle/$W $MAPS $NATIVE "$@" $GARGS > $OD/render_show.log 2>&1
  for k in $(seq $D0 $((D1 - 1))); do f=$(printf "%04d" $k); g=$(printf "%04d" $((OFF + k))); ln -f $OD/show/f$f.png out/$TAG/act3/f$g.png; ln -f $OD/show/m$f.png out/$TAG/act3/m$g.png; done
  E=$((OFF + D1)); [ $E -gt $N ] && N=$E
  echo "$TAG part $W frames $D0:$D1 -> act3 $((OFF + D0))-$((OFF + D1 - 1))"
done
echo "$TAG act3 godot $(( $(date +%s) - T0 )) s, $N frames (81.4 -> $(python3 -c "print(round(81.4 + ($N - 1) / 30, 3))"))"
ffmpeg -loglevel error -y -framerate 30 -i out/$TAG/act3/f%04d.png -ss 81.4 -t $(python3 -c "print($N / 30)") -i "$SONG" -map 0:v -map 1:a -frames:v $N -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest out/$TAG/act3.mp4
