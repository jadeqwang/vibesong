#!/bin/bash
# springs-on re-render, ONE chunk per clip (12-08 fix: chunked fast-forward reset the springs every 15 frames)
cd "$(dirname "$0")"; P=/home/jade/Documents/vibesong/.venv/bin/python
for suf in "" _j1b _j1c; do
  for c in run spin dance; do
    GTO=3600 CH=999 SUF=$suf MODES=spring ./render_all.sh $c
    $P measure.py out/${c}${suf}_on
    $P penetration.py anim/$c$suf.glb out/${c}${suf}_on
  done
done
echo RERENDER_DONE
