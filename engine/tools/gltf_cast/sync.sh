#!/usr/bin/env bash
# engine_gltf: pull the bake-off glTF cast into the engine (READ-ONLY on bakeoff/): characters, guitar props, song + take clips,
# timemaps, scene json -> engine/assets/cast_gltf/ (+ MANIFEST.txt with source mtimes / sizes). Re-run after the asset agents update.
# usage: engine/tools/gltf_cast/sync.sh
set -e; SRC=/home/jade/Documents/vibesong/bakeoff/common; DST=/home/jade/Documents/vibesong/engine/assets/cast_gltf
mkdir -p $DST; : > $DST/MANIFEST.txt
for f in characters/jade.glb characters/max.glb characters/charlie.glb props/strat.glb props/acoustic.glb \
         anim/jade_walkjump_song.glb anim/max_walkstrum_song.glb anim/charlie_walkstrum_song.glb \
         anim/jade_walkjump.glb anim/max_walkstrum.glb anim/charlie_walkstrum.glb \
         anim/timemap_jade.json anim/timemap_max.json anim/timemap_charlie.json scene_82_86.json; do
  b=$(basename $f); cp -p $SRC/$f $DST/$b.tmp && mv $DST/$b.tmp $DST/$b
  echo "$b $(stat -c '%y %s' $SRC/$f) $(md5sum < $SRC/$f | cut -c1-12)" >> $DST/MANIFEST.txt
done
echo "synced $(wc -l < $DST/MANIFEST.txt) files -> $DST ($(du -sh $DST | cut -f1))"; cat $DST/MANIFEST.txt
