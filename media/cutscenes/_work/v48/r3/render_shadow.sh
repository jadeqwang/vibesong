#!/bin/bash
# v48_acting r3: timing variants for 05 t1 and 06 B3, rendered from the SHADOW tree engine_v48act (private copies of act3/card05.js and
# scenes/paper_inserts.js; the real files and the live clips are never touched, so parallel units' renders can't pick up a variant).
set -u; R=/home/jade/Documents/vibesong; S=$R/engine_v48act; O=$R/engine/out/review/v48/acting
cd $S; export TMPDIR=$R/engine/out/dev/tmp
gpuwait(){ while [ $(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits) -gt 20000 ]; do sleep 20; done; }
run(){ gpuwait; node render.js --show main --from $1 --to $2 --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --mp4 $O/$3.mp4 --audio --workers 1 > $O/$3.log 2>&1; echo "$3 exit $? pageerr $(grep -ci pageerror $O/$3.log)"; }
for K in +0 +2 +4 +6; do python3 $R/engine/out/dev/tmp/card05_v48.py src/scenes/act3/card05.js "v48_t1_shift$K"; run 105.6 110.8 05_t1_shift$K; done
python3 $R/engine/out/dev/tmp/card05_v48.py src/scenes/act3/card05.js b2fix_shift+0
for K in -6 -4 -2 +0 +2 +4 +6; do sed -i -E "s/^const CARDS_V47 = \{ p03: '([^']*)', p04: '([^']*)', p06: '[^']*' \};/const CARDS_V47 = { p03: '\1', p04: '\2', p06: 'v48_B3_shift$K' };/" src/scenes/paper_inserts.js
  grep -q "p06: 'v48_B3_shift$K'" src/scenes/paper_inserts.js || { echo "flip failed $K"; exit 1; }; run 141.5 148 06_B3_shift$K; done
echo ALL DONE
