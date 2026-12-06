#!/bin/bash
# r6/m/tail.sh TAG [SRC=M4] : r6 mouth fork expression loop (no viewer copy). Symlinks SRC's build files to TAG (unless TAG already has a .glb),
#  r6/m/fit_expr6.py (env EXPRLOCK) -> run15 expr scores -> region omouth. Env NOFIT=1 reuses SRC expr shots.
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; S=${2:-M4}; export TMPDIR=$PWD/tmp; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
if [ ! -e build/$T.glb ]; then for f in .glb _base.npz _fit.npz _look.json _shots.json _tex_final.png _etex_final.png; do ln -sf $S$f build/$T$f; done; fi
if [ -n "$NOFIT" ]; then cp build/${S}_expr_shots.json build/${T}_expr_shots.json
else flock /tmp/vibesong-gpu.lock nice -n 10 .venv/bin/python r6/m/fit_expr6.py $T 2>&1 | grep -v -E "$G"; fi
nice -n 10 .venv/bin/python metric/run15_r6m.py $T build/${T}_expr_shots.json 2>&1 | grep -E "^head_" | cut -c1-250
nice -n 10 .venv/bin/python tools/region.py $T omouth 2>&1 | grep -E "^omouth" | cut -c1-120
rm -f tmp/_m15_r6m_*.npz 2>/dev/null
