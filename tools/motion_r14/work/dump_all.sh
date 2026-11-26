#!/usr/bin/env bash
cd /home/jade/Documents/vibesong/engine; export TMPDIR=$PWD/out/dev/tmp; W=out/dev/motion_r14/work
d() { timeout 1500 node $W/dump.mjs --out $W/$1.json --from 81.4 --to 86.6 --rate 120 --q "$2" --hero ${3:-jade} > $W/$1.log 2>&1; echo "$1 $(tail -1 $W/$1.log)"; }
d mix_jade "&cast=r10&pants=v1&walk=mix"
d cur_jade "&cast=r10&pants=v1"
d mb_jade "&cast=r10&pants=v1&walk=mocapB"
d mix_max "&cast=r10&pants=v1&walk=mix" max
d ka_jade "&cast=r10&pants=v1&walk=keyA"
d hy_jade "&cast=r10&walk=hymo"
