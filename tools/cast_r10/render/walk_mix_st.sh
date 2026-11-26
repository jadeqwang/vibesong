#!/usr/bin/env bash
# stills at the show camera: st.sh <name> [flags]  -> out/dev/walk_mix/st/<name>/ + <name>_grid.jpg
ENG=/home/jade/Documents/vibesong/engine; cd $ENG; export TMPDIR=$ENG/out/dev/tmp; O=$ENG/out/dev/walk_mix/st
F="--show main --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl --cast r10 --pants v1"
name=$1; shift; T="82.0 82.5 83.0 83.4 83.7 83.9 84.1 84.4 84.8 85.2 85.6 86.0"; mkdir -p $O/$name
node render.js $F "$@" --stills "$(echo $T | tr ' ' '\n' | sed "s#.*#&:$O/$name/t&.png#" | paste -sd, -)" > $O/$name.log 2>&1; tail -1 $O/$name.log
ffmpeg -v error -y -pattern_type glob -i "$O/$name/t*.png" -vf "scale=480:-1,tile=4x3" -frames:v 1 $O/${name}_grid.jpg
