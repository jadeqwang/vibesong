#!/usr/bin/env bash
# usage: st.sh <outdir> <extra flags...> ; stills 83.3..84.4 at 1920x1080
ENG=/home/jade/Documents/vibesong/engine; cd $ENG; export TMPDIR=$ENG/out/dev/tmp
O=$1; shift; mkdir -p $O
F="--show main --res ${RES:-1920x1080} --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl --cast r10"
T=${T:-"83.3 83.4 83.5 83.6 83.7 83.8 83.9 84.0 84.1 84.2 84.3 84.4"}
S=$(echo $T | tr ' ' '\n' | sed "s#.*#&:$O/t&.png#" | paste -sd, -)
node render.js $F "$@" --stills "$S" > $O/log.txt 2>&1; tail -1 $O/log.txt
