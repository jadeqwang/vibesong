#!/bin/bash
# v48_dance: render insert variants from the SHADOW tree engine_v48dance (private copy of src/show/main.js; the real tree stays DANCE_INS_V48 null).
#   render_shadow.sh SLOT FROM TO TAKE [TAKE...]
set -u; R=/home/jade/Documents/vibesong; S=$R/engine_v48dance; O=$R/engine/out/review/v48/v48_dance; slot=$1; from=$2; to=$3; shift 3
cd $S; export TMPDIR=$R/engine/out/dev/tmp
for take in "$@"; do
  sed -i -E "s/^  const DANCE_INS_V48 = \{.*\};/  const DANCE_INS_V48 = { s1: null, s2: null };/" src/show/main.js
  sed -i -E "s/^  const DANCE_INS_V48 = \{ s1: null, s2: null \};/  const DANCE_INS_V48 = { s1: null, s2: null, $slot: '$take' };/" src/show/main.js
  grep -q "$slot: '$take'" src/show/main.js || { echo "flip failed $take"; exit 1; }
  node render.js --show main --from $from --to $to --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --mp4 $O/${slot}_$take.mp4 --audio --workers 1 > $O/${slot}_$take.log 2>&1
  echo "$slot $take exit $? pageerr $(grep -ci pageerror $O/${slot}_$take.log) dance: $(grep -o '\[dance\][^\"]*' $O/${slot}_$take.log | head -1)"
done
