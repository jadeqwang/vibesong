#!/usr/bin/env bash
# walk_mix clip: 81.4-86.4 960x540 30fps + audio. Usage: clip.sh <name> [extra flags]  -> out/dev/walk_mix/clips/<name>.mp4 + 12fps grids
set -u
ENG=/home/jade/Documents/vibesong/engine; cd $ENG; export TMPDIR=$ENG/out/dev/tmp; O=$ENG/out/dev/walk_mix/clips
F="--show main --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --art2d pl --cast r10 --workers 1 --from 81.4 --to 86.4 --audio"
name=$1; shift
node render.js $F "$@" --mp4 $O/$name.mp4 > $O/$name.log 2>&1; echo "$name $(tail -1 $O/$name.log)"
ffmpeg -v error -y -i $O/$name.mp4 -vf "fps=12,scale=320:-1,tile=6x5" -frames:v 2 $O/${name}_g%d.jpg
