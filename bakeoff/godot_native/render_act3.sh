#!/usr/bin/env bash
# Act-3 clip past 86.385 (engine/checkpoints/native_drop_a1.md): the first half 81.4-86.367 (render_clip.sh, world ../godot_look/world)
# + act3.drop from 86.4 (world ../drop_oracle/world, native world + behaviour where ported, oracle fallback elsewhere), joined into
# one PNG sequence + mp4 with the song:   render_act3.sh <tag> [native_main args for both parts]
#   REUSE=<tag>   take the first half from an existing render (out/<tag>/show/f0000-0149.png, hard links) instead of re-rendering
#   DROP_FRAMES=a:b   frames of the drop export (default 0:13 = shot A1, 86.4-86.8; the export holds 0:50 = up to 88.033)
#   NATIVE=...    as render_clip.sh (default "--native all --bhv native")
# Each Godot run takes the GPU lock itself (never wrap this script in flock). Output: out/<tag>/act3/f%04d.png (+ m%04d masks), act3.mp4.
set -e; cd "$(dirname "$0")"; TAG=$1; shift
NATIVE=${NATIVE-"--native all --bhv native"}
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
SONG="/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3"
GARGS=$(python3 -c "import json,sys;print(json.load(open('look/presets_v7_snapshot.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v8}")
DF=${DROP_FRAMES:-0:13}; D0=${DF%%:*}; D1=${DF##*:}
mkdir -p out/$TAG out/${TAG}_drop out/$TAG/act3; T0=$(date +%s)
if [ -n "$REUSE" ]; then
  for k in $(seq 0 149); do f=$(printf "%04d" $k); ln -f out/$REUSE/show/f$f.png out/$TAG/act3/f$f.png; [ -f out/$REUSE/show/m$f.png ] && ln -f out/$REUSE/show/m$f.png out/$TAG/act3/m$f.png; done
  echo "$TAG first half from $REUSE"
else
  ./render_clip.sh $TAG "$@"
  for k in $(seq 0 149); do f=$(printf "%04d" $k); ln -f out/$TAG/show/f$f.png out/$TAG/act3/f$f.png; ln -f out/$TAG/show/m$f.png out/$TAG/act3/m$f.png; done
fi
# act3.drop part: the drop export's own frames (camera sub-frames, tracks), native objects remapped by out/oracle_map_drop.json
flock /tmp/vibesong-gpu.lock $G --position 7680,2160 --path . --fixed-fps 240 -- --cam show --out out/${TAG}_drop --frames $D0:$D1 \
  --world ../drop_oracle/world --oracle_map out/oracle_map_drop.json $NATIVE "$@" $GARGS > out/${TAG}_drop/render_show.log 2>&1
for k in $(seq $D0 $((D1 - 1))); do f=$(printf "%04d" $k); g=$(printf "%04d" $((150 + k - D0))); ln -f out/${TAG}_drop/show/f$f.png out/$TAG/act3/f$g.png; ln -f out/${TAG}_drop/show/m$f.png out/$TAG/act3/m$g.png; done
N=$((150 + D1 - D0)); echo "$TAG act3 godot $(( $(date +%s) - T0 )) s, $N frames (81.4 -> $(python3 -c "print(round(81.4 + ($N - 1) / 30, 3))"))"
ffmpeg -loglevel error -y -framerate 30 -i out/$TAG/act3/f%04d.png -ss 81.4 -t $(python3 -c "print($N / 30)") -i "$SONG" -map 0:v -map 1:a -frames:v $N -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest out/$TAG/act3.mp4
