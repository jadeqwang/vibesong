#!/usr/bin/env bash
# quick set stills, one lock hold: ./stills.sh <tag> "t1 t2 ..." [runner args]; each still renders from t-0.25 (cheap)
cd "$(dirname "$0")"; TAG=$1; TS=$2; shift 2; mkdir -p out/$TAG
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
flock /tmp/vibesong-gpu.lock bash -c "for t in $TS; do f=\$(python3 -c \"print(round(\$t-0.25,3))\"); timeout 300 $G --position 7680,2160 --path . -- --run run.json --from \$f --shots \$t --shot_dir out/$TAG $* >> out/$TAG/render.log 2>&1; done"
grep -E "SCRIPT ERROR|SHADER ERROR" out/$TAG/render.log | sort | uniq -c | head; ls out/$TAG
