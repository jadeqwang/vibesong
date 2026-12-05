#!/bin/bash
# h13r.sh RUN GLB LOOK.json ['NAME:k=v;..' ...] : r13 hair render through the PRIVATE viewer hair3/godot13 (render.sh takes the GPU lock itself: never wrap). ONLY='crown temple' limits regions.
# -> out/h13_NAME/REG__VIEW.png for each NAME. Stops if the shot list fails (a missing shots file hangs the viewer with the lock held).
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; export TMPDIR=$PWD/../tmp; RUN=$1; GLB=$2; LK=$3; shift 3; rm -f out/h13_${RUN}_shots.json
../.venv/bin/python h13shots.py ${B13:-r25dA} out/h13_${RUN}_shots.json "$@" | grep SHOTS || { echo "h13r: shot list failed"; exit 1; }
[ -s out/h13_${RUN}_shots.json ] && [ -s $GLB ] && [ -s $LK ] || { echo "h13r: missing input"; exit 1; }
rm -rf out/h13run_$RUN; nice godot13/render.sh $GLB out/h13_${RUN}_shots.json out/h13run_$RUN $LK | grep -iE "error|fail" | head -5
for a in "$@"; do n=${a%%:*}; mkdir -p out/h13_$n; for f in out/h13run_$RUN/${n}@*.png; do mv $f out/h13_$n/$(basename ${f#*@}); done; done; rm -rf out/h13run_$RUN
