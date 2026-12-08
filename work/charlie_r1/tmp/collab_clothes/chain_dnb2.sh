#!/bin/bash
# xcc refit onto dnb, part 2 (CPU): applyfit, drawn-neckline neckfit, subdiv, sleevext, taper, drape, projtex, texclamp, dress, hidemask
set -e; cd "$(dirname "$0")"; T=dnb; G=${GT:-dnb}; PY=../../.venv/bin/python
export XCC_BODY=build/xcc_${T}R.glb XCC_CAM=male/xcc_cam2_$T.json XCC_ROMPOSES=male/rom_$T.json
[ -f garments_${G}b.npz ] || $PY applyfit.py garments_${T}a.npz garments_${G}b.npz suit04_tee=gf_${T}_tee.npz suit04_jeans=gf_${T}_jeans.npz boots_toigo=gf_${T}_boots.npz | tail -n 1
$PY neckfit_d.py garments_${G}b.npz garments_${G}c.npz neckline_$T.npz ${NOUT:-2.5} | tail -n 1
$PY subdiv.py garments_${G}c.npz garments_${G}f0.npz suit04_tee:2:40 suit04_jeans:1:6 | tail -n 1
if [ -n "$NOSLEEVE" ]; then cp garments_${G}f0.npz garments_${G}f.npz; else $PY sleevext.py garments_${G}f0.npz garments_${G}f.npz | tail -n 2; fi
$PY taper.py garments_${G}f.npz garments_${G}g.npz 0.016 0.0 0.06 | tail -n 1
$PY drape.py garments_${G}g.npz garments_${G}i.npz suit04_tee:150:0.5:0.004:1500 | tail -n 1
$PY projtex.py garments_${G}i.npz suit04_tee 2 tex/tee_${G}p5.png 2048 --others suit04_jeans,boots_toigo --hp 1.5 | tail -n 1
$PY projtex.py garments_${G}i.npz suit04_jeans 3 tex/jeans_${G}p3.png 2048 --others suit04_tee,boots_toigo --hp 3 | tail -n 1
$PY projtex.py garments_${G}i.npz boots_toigo 4 tex/boots_${G}p3.png 1024 --others suit04_tee,suit04_jeans --hp 3 | tail -n 1
$PY texclamp.py tex/tee_${G}p5.png tex/tee_${G}p6.png | tail -n 1
$PY texclamp.py tex/jeans_${G}p3.png tex/jeans_${G}p6.png 0.7 1.35 | tail -n 1
$PY texclamp.py tex/boots_${G}p3.png tex/boots_${G}p6.png 0.5 1.6 | tail -n 1
sed -e "s/tee_p6/tee_${G}p6/; s/jeans_p6/jeans_${G}p6/; s/boots_p6/boots_${G}p6/" spec_c6.json > spec_$G.json
$PY dress.py garments_${G}i.npz spec_$G.json build/xcc_${T}R.glb build/xcc_${G}d.glb | tail -n 2
$PY hidemask_b.py garments_${G}i.npz spec_$G.json masks_$G 2>&1 | grep -v covered | tail -n 3
