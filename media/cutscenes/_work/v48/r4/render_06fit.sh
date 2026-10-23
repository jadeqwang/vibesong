#!/bin/bash
# v48_acting r4: 06 B3 variants around the real fit (+0.933 s), from the SHADOW tree engine_v48act (private paper_inserts.js; live files untouched)
set -u; R=/home/jade/Documents/vibesong; S=$R/engine_v48act; O=$R/engine/out/review/v48/acting; cd $S; export TMPDIR=$R/engine/out/dev/tmp
for K in -6 -3 +0 +3 +6; do
  while [ $(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits) -gt 20000 ]; do sleep 20; done
  sed -i -E "s/p06: '[^']*' \};/p06: 'v48_B3fit_shift$K' };/" src/scenes/paper_inserts.js; grep -q "p06: 'v48_B3fit_shift$K'" src/scenes/paper_inserts.js || { echo "flip failed $K"; exit 1; }
  node render.js --show main --from 141.5 --to 148 --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --mp4 $O/06_B3fit_shift$K.mp4 --audio --workers 1 > $O/06_B3fit_shift$K.log 2>&1
  echo "06_B3fit_shift$K exit $? pageerr $(grep -ci pageerror $O/06_B3fit_shift$K.log)"; done
echo ALL DONE
