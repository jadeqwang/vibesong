#!/usr/bin/env bash
# motion_r14 close-up clips (Jade, pz view, 24 fps, 83.50-85.50): current --walk mix vs --walk mix --phys r14; + the source ref D
ENG=/home/jade/Documents/vibesong/engine; cd $ENG; export TMPDIR=$ENG/out/dev/tmp; O=$ENG/out/dev/motion_r14/clips; mkdir -p $O
T=$(../.venv/bin/python -c "print(','.join(f'{83.5+k/24:.4f}' for k in range(49)))")
node out/dev/walk_mix/work/probe.mjs --out $O/cur --times $T --q "&pants=v1&walk=mix" --res 640x720 --views pz > $O/cur.log 2>&1; tail -1 $O/cur.log
node out/dev/walk_mix/work/probe.mjs --out $O/fix --times $T --q "&pants=v1&walk=mix&phys=r14" --res 640x720 --views pz > $O/fix.log 2>&1; tail -1 $O/fix.log
