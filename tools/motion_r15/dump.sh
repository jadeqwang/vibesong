#!/usr/bin/env bash
# motion_r15 dumps (evaluated world joints at 120 Hz, 81.4-86.6) via motion_r14/work/dump.mjs. usage: dump.sh name "query" hero
cd /home/jade/Documents/vibesong/engine; export TMPDIR=$PWD/out/dev/tmp; W=out/dev/motion_r15/work
timeout 3000 node out/dev/motion_r14/work/dump.mjs --out $W/$1.json --from 81.4 --to 86.6 --rate 120 --q "$2" --hero ${3:-jade} > $W/$1.log 2>&1; echo "$1 $(tail -1 $W/$1.log)"
