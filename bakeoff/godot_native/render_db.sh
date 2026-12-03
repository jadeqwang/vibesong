#!/usr/bin/env bash
# (db) DANCE BATTLE native Godot render (engine/checkpoints/native_battle_world.md "DANCE", out/db/DANCE_BRIEF.md): window s100-s356
# (110.4667-119.0), s = round(t * 30) - 3214. Geometry from two oracle exports: world_st idx 25-84 (s100-s159; idx i -> s = i + 75) and
# world_bt idx 0-196 (s160-s356; s = i + 160). Behaviour: db_bhv (cameras / look / spots / hides) + FXB / FXP / CAST modules.
# Output out/<tag>/db/f%04d.png + m%04d.png (hero masks), indexed by s.
#   render_db.sh <tag> [native_main args for all parts, e.g. --smooth_cast ../act3_cast/cast_db1 --db_notrip 1]
#   DB_PARTS="world_st:25:85 world_bt:0:197"   exports + export frame ranges (b exclusive). The no-trip variant only needs s320-s356:
#            DB_PARTS="world_bt:160:197" ./render_db.sh <tag>_nt --db_notrip 1 ...
#   FX maps: out/native_map_<W>_fx.json is appended automatically if present; DB_FXMAPS="out/a_<W>.json,out/b_<W>.json" adds more
#            (the literal <W> is replaced by the export name, e.g. DB_FXMAPS="out/native_map_<W>_dbfx.json").
#   NATIVE=...  (default "--native all --bhv native"). Maps: tools/db_maps.sh (world_bt) + tools/st_maps.sh world_st.
# Each Godot run takes the GPU lock itself (never wrap this script in flock).
set -e; cd "$(dirname "$0")"; TAG=$1; shift
NATIVE=${NATIVE-"--native all --bhv native"}
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
GARGS=$(python3 -c "import json,sys;print(json.load(open('look/presets_v7_snapshot.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v8}")
PARTS=${DB_PARTS:-"world_st:25:85 world_bt:0:197"}
mkdir -p out/$TAG/db; T0=$(date +%s)
for P in $PARTS; do
  W=${P%%:*}; R=${P#*:}; D0=${R%%:*}; D1=${R##*:}
  NM=out/native_map_$W.json
  [ -f out/native_map_${W}_fx.json ] && NM=$NM,out/native_map_${W}_fx.json || true
  for X in $(echo "${DB_FXMAPS:-}" | tr ',' ' '); do X=${X//<W>/$W}; [ -f "$X" ] && NM=$NM,$X || echo "WARN missing FX map $X"; done
  MAPS="--oracle_map out/oracle_map_$W.json --native_map $NM"
  OFF=$(python3 -c "import json;print(round(json.load(open('../drop_oracle/$W/tracks.json'))['t'][0]*30 - 3214))")
  OD=out/${TAG}_db_$W; mkdir -p $OD
  flock /tmp/vibesong-gpu.lock $G --position 7680,2160 --path . --fixed-fps 240 -- --cam show --out $OD --frames $D0:$D1 \
    --world ../drop_oracle/$W $MAPS $NATIVE "$@" $GARGS > $OD/render_show.log 2>&1
  for k in $(seq $D0 $((D1 - 1))); do f=$(printf "%04d" $k); g=$(printf "%04d" $((OFF + k))); ln -f $OD/show/f$f.png out/$TAG/db/f$g.png; ln -f $OD/show/m$f.png out/$TAG/db/m$g.png; done
  echo "$TAG part $W frames $D0:$D1 -> db s $((OFF + D0))-$((OFF + D1 - 1)) ($(grep -c -iE "SCRIPT ERROR|SHADER ERROR" $OD/render_show.log || true) script/shader errors)"
done
echo "$TAG db godot $(( $(date +%s) - T0 )) s"
