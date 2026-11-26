#!/usr/bin/env bash
# walk_r11 deliverables: 81.4-86.4 at 960x540 with audio, r10 cast; one clip per variant
set -u
ENG=/home/jade/Documents/vibesong/engine; cd $ENG; export TMPDIR=$ENG/out/dev/tmp; O=$ENG/../docs/pages/walk_r11_local
F="--show main --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl --cast r10 --workers 1 --from 81.4 --to 86.4 --audio"
r() { local name=$1; shift; node render.js $F "$@" --mp4 $O/walk_r11_${name}_v1.mp4 > $ENG/out/dev/walk_r11/clips/final_${name}.log 2>&1; echo "$name $(tail -1 $ENG/out/dev/walk_r11/clips/final_${name}.log)"; }
r cur
r hymo --walk hymo
r hymo2 --walk hymo2
r skin --skin jade
r skinhymo2 --skin jade --walk hymo2
