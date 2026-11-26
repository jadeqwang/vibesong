#!/usr/bin/env python3
"""r8e cast (Max): snap the skin-coloured cells of a grafted head's face states (faces/genstates_<tag>.js) to the head's main
skin material, so a closed / half / happy eye shows the face's own skin (the PixelLab edits carry a slightly different skin;
after genface_bake.py --skin_to it showed as pale patches where the eye whites were).  genstates_skinsnap.py <tag> [--tol 0.07]"""
import argparse, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); from graft_head import oklab, is_skin
ROOT = Path(__file__).resolve().parents[2]; F = ROOT / 'engine/src/core/heromodels/faces'; W = ROOT / 'engine/out/review/chars3d_r7/face_r8/work'
ap = argparse.ArgumentParser(); ap.add_argument('tag'); ap.add_argument('--tol', type=float, default=0.07); a = ap.parse_args()
p = F / f'genstates_{a.tag}.js'; t = p.read_text(); h = t[:t.index('export default ') + 15]; S = json.loads(t[len(h):].rstrip().rstrip(';'))
d = np.load(W / f'graft_{a.tag}.npz'); Q, pal = d['Q'], d['pal'].astype(int)
v, c = np.unique(Q[Q > 0], return_counts=True); sk = [(cc, q - 1) for q, cc in zip(v, c) if is_skin(pal[q - 1][None])[0]]; sq = max(sk)[1]
base = oklab(pal[sq][None])[0]; main = f'g{a.tag}_{sq}'
col = {f'g{a.tag}_{q}': pal[q] for q in range(len(pal))}; col.update({k: np.array([int(x[i:i + 2], 16) for i in (1, 3, 5)]) for k, x in S.get('extraPalette', {}).items()})
n = 0
for L in S['layers'].values():
    for cells in L.values():
        for cell in cells:
            c3 = col.get(cell[2])
            if c3 is not None and is_skin(c3[None])[0] and np.sqrt(((oklab(c3[None])[0] - base) ** 2).sum()) < a.tol: cell[2] = main; n += 1
p.write_text(h + json.dumps(S) + ';\n'); print('snapped', n, 'cells to', main, '#%02x%02x%02x' % tuple(pal[sq]))
