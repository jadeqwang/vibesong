#!/usr/bin/env bash
# turn_join chain (sequential GPU, one job at a time): engine-side world export 81.30-83.00 -> Godot render (show cam) -> engine render 79.8-83.0.
# usage: ./run_chain.sh [steps...]  steps: export maps bursts ui prep godot engine   (default: all). Log: out/chain.log
set -e; cd "$(dirname "$0")"; R=$(pwd); ENG=/home/jade/Documents/vibesong/engine
FROM=81.3; TO=83.0; W=world
STEPS=${*:-export maps bursts ui prep godot engine}
has() { [[ " $STEPS " == *" $1 "* ]]; }
ts() { date +%H:%M:%S; }
if has export; then T=$(date +%s); node tools/export_world.mjs --out $W --from $FROM --to $TO > out/export.log 2>&1; echo "$(ts) export $(( $(date +%s)-T )) s: $(tail -1 out/export.log)"; fi
if has maps;   then T=$(date +%s); FROM=$FROM TO=$TO node tools/dump_maps.mjs $W > out/maps.log 2>&1; echo "$(ts) maps $(( $(date +%s)-T )) s: $(tail -1 out/maps.log)"; fi
if has bursts; then T=$(date +%s); FROM=$FROM TO=$TO node tools/dump_bursts.mjs $W/bursts.json > out/bursts.log 2>&1; echo "$(ts) bursts $(( $(date +%s)-T )) s: $(tail -1 out/bursts.log)"; fi
if has ui;     then T=$(date +%s); FROM=$FROM N=52 node tools/dump_ui.mjs $W/ui > out/ui.log 2>&1; echo "$(ts) ui $(( $(date +%s)-T )) s: $(tail -1 out/ui.log)"; fi
if has prep;   then python3 tools/filter_vis.py $W > out/prep.log 2>&1; python3 tools/tracks.py $W >> out/prep.log 2>&1; /home/jade/Documents/vibesong/.venv/bin/python tools/prep_godot.py $W >> out/prep.log 2>&1; echo "$(ts) prep: $(tail -3 out/prep.log | tr '\n' ' ')"; fi
if has godot;  then T=$(date +%s); CAMS=show ./render_join.sh j1; echo "$(ts) godot $(( $(date +%s)-T )) s"; fi
if has engine; then T=$(date +%s); mkdir -p out/eng; rm -rf out/eng/fr; cd $ENG; export TMPDIR=$ENG/out/dev/tmp
  node render.js --show main --res 960x540 --fps 30 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl --cast r10 --pants v1 --walk mix --phys r15 --mblur 8 --shutter 0.33 --gltf v7 \
    --from 79.8 --to 83.0 --audio --mp4 $R/out/eng/show_798_830.mp4 --out $R/out/eng/fr > $R/out/eng/render.log 2>&1; cd $R; echo "$(ts) engine $(( $(date +%s)-T )) s: $(tail -1 out/eng/render.log)"; fi
echo "$(ts) CHAIN DONE"
