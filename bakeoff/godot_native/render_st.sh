#!/usr/bin/env bash
# Act-3 STAGE window native Godot render (engine/checkpoints/native_stage_world.md): one Godot run per oracle export
# (bakeoff/drop_oracle/world_st = 109.6333-112.4333: the band shot s75-s99, T1 s100-s135, RAP_FACE s136-s159; world_v2c = 107.1667-107.2:
# the verse-2 Room B K shot tail s1-s2), joined into the stage frame index out/<tag>/st/f%04d.png (+ m%04d hero masks),
# s = round(t * 30) - 3214 (t = 107.1333 + s / 30): world_st idx i -> s = i + 75, world_v2c idx i -> s = i + 1. s3-s74 = card 05 (master frames,
# not rendered here).   render_st.sh <tag> [native_main args for all parts]
#   ST_PARTS="world_st:a:b world_v2c:a:b"   exports + export frame ranges (b exclusive; default all = 0:85 + 0:2)
#   NATIVE=...  as render_clip.sh (default "--native all --bhv native")
# Maps per export: tools/st_maps.sh world_st, tools/v2_maps.sh world_v2c (+ out/native_map_<W>_fx.json from FX if present).
# Each Godot run takes the GPU lock itself (never wrap this script in flock).
set -e; cd "$(dirname "$0")"; TAG=$1; shift
NATIVE=${NATIVE-"--native all --bhv native"}
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
GARGS=$(python3 -c "import json,sys;print(json.load(open('look/presets_v7_snapshot.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v8}")
PARTS=${ST_PARTS:-"world_st:0:85 world_v2c:0:2"}
mkdir -p out/$TAG/st; T0=$(date +%s)
for P in $PARTS; do
  W=${P%%:*}; R=${P#*:}; D0=${R%%:*}; D1=${R##*:}
  MAPS="--oracle_map out/oracle_map_$W.json --native_map out/native_map_$W.json$([ -f out/native_map_${W}_fx.json ] && echo ,out/native_map_${W}_fx.json || true)"
  OFF=$(python3 -c "import json;print(round(json.load(open('../drop_oracle/$W/tracks.json'))['t'][0]*30 - 3214))")
  OD=out/${TAG}_$W; mkdir -p $OD
  flock /tmp/vibesong-gpu.lock $G --position 7680,2160 --path . --fixed-fps 240 -- --cam show --out $OD --frames $D0:$D1 \
    --world ../drop_oracle/$W $MAPS $NATIVE "$@" $GARGS > $OD/render_show.log 2>&1
  for k in $(seq $D0 $((D1 - 1))); do f=$(printf "%04d" $k); g=$(printf "%04d" $((OFF + k))); ln -f $OD/show/f$f.png out/$TAG/st/f$g.png; ln -f $OD/show/m$f.png out/$TAG/st/m$g.png; done
  echo "$TAG part $W frames $D0:$D1 -> st s $((OFF + D0))-$((OFF + D1 - 1)) ($(grep -c -iE "SCRIPT ERROR|SHADER ERROR" $OD/render_show.log || true) script/shader errors)"
done
echo "$TAG st godot $(( $(date +%s) - T0 )) s"
