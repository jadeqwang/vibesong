#!/bin/bash
# Rebuild xcc14 (Charlie clothes, "garments fitted" milestone) from garments_c.npz (= fitall suit04 + toigo boots, gfit tee/jeans,
# boots affine, neckfit; see STATUS.md). CPU only except the last render (gpu_yield via rend.sh).
set -eu; cd "$(dirname "$0")"; PY=../../.venv/bin/python
$PY subdiv.py garments_c.npz garments_f0.npz suit04_tee:2:40 suit04_jeans:1:6      # 7 mm tee edges: no chord sag poke-through
$PY sleevext.py garments_f0.npz garments_f.npz                                        # sleeve hem straight, covers the painted proxy sleeve
$PY taper.py garments_f.npz garments_g.npz 0.016 0.0 0.06                             # fitted sleeves (16 mm gap)
$PY drape.py garments_g.npz garments_i.npz suit04_tee:150:0.5:0.004:1500             # cloth spans concavities, widths kept
$PY projtex.py garments_i.npz suit04_tee 2 tex/tee_p5.png 2048 --others suit04_jeans,boots_toigo --hp 1.5
$PY texclamp.py tex/tee_p5.png tex/tee_p6.png
$PY texclamp.py tex/jeans_p3.png tex/jeans_p6.png 0.7 1.35                            # jeans_p3/boots_p3: projtex --hp 3 on garments_c
$PY texclamp.py tex/boots_p3.png tex/boots_p6.png 0.5 1.6
$PY dress.py garments_i.npz spec_c6.json ../../build/p29x1.glb build/xcc14.glb       # appends 3 skinned garment nodes to the pin glb
$PY hidemask.py garments_i.npz spec_c5.json masks_i                                    # proxy hide mask (look key xcc_hide)
# look_xcc_i.json = p29x1_look + xcc_hide {Charcoal: masks_i png, Denim: all} + matte XCC_Tee/XCC_Denim/XCC_Boots entries
./rend.sh build/xcc14.glb xcc_shots_jc.json r_xcc14 look_xcc_i.json
