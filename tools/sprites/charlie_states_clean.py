#!/usr/bin/env python3
"""r8e Charlie: drop lip-red specks (r - g > 70) that PixelLab eye / brow edits leave in the eye / brow layers of genstates_<tag>.js.
  charlie_states_clean.py <tag>"""
import json, sys
from pathlib import Path
F = Path(__file__).resolve().parents[2] / 'engine/src/core/heromodels/faces'
tag = sys.argv[1]; p = F / f'genstates_{tag}.js'; head, body = p.read_text().split('export default ', 1)
S = json.loads(body.rstrip().rstrip(';')); D = json.loads((F / f'gen_{tag}.js').read_text().split('export default ', 1)[1].rstrip().rstrip(';'))
pal = {f'g{tag}_{i}': c for i, c in enumerate(D['palette'])}; pal.update(S['extraPalette'])
red = lambda h: (lambda c: c[0] - c[1] > 70 and c[0] > 150)([int(h[i:i + 2], 16) for i in (1, 3, 5)])
n = 0
for L in ('eyes', 'brows'):
    for st, cells in S['layers'][L].items():
        keep = [c for c in cells if not red(pal[c[2]])]; n += len(cells) - len(keep); S['layers'][L][st] = keep
# closed / half lids: the edit's lid skin is a slightly different tone than the face (reads as a patch) -> the face's own skin entry
import numpy as np
from PIL import Image
W = F.parents[3] / 'out/review/chars3d_r7/face_r8/work/gs'
fr = np.array(Image.open(W / f'{tag}_front.png').convert('RGBA')).astype(int)[21:34, 10:54]
c = fr[..., :3][(fr[..., 3] > 128) & (fr[..., 0] > 200) & (fr[..., 0] - fr[..., 2] > 40)]; med = np.median(c, 0)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)])
skinq = min((k for k in pal if k.startswith(f'g{tag}_') and not k.startswith(f'g{tag}_x')), key=lambda k: ((rgb(pal[k]) - med) ** 2).sum())
isskin = lambda h: (lambda v: v[0] > 190 and v[0] - v[2] > 35 and v[0] - v[1] < 70)(rgb(h))
m = 0
for st in ('closed', 'half', 'happy'):
    cells = S['layers']['eyes'].get(st, [])
    for cc in cells:
        if isskin(pal[cc[2]]) and cc[2] != skinq: cc[2] = skinq; m += 1
p.write_text(head + 'export default ' + json.dumps(S) + ';\n'); print('removed', n, 'lid cells ->', skinq, pal[skinq], m)
