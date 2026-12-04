"""r4_jawdiag.py DUMP_DIR OUT.png: what the Faceit jawOpen shape does on the fitted head. Fits the implied hinge (rotation
about the x axis: pivot y,z + angle) to the moving lower-face verts, prints the DEF jaw bone pivot from the rig, the
DEF-jaw weight profile along the midline, and draws a side (x = midline slice) diagram: basis vs jawOpen + pivots."""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw
D, OUTP = sys.argv[1], sys.argv[2]
h = dict(np.load(os.path.join(D, 'dump_Head.npz'))); info = json.load(open(os.path.join(D, 'dump_info.json')))
B = h['sk_Basis']; Jo = h['sk_jawOpen']; d = Jo - B; mag = np.linalg.norm(d, axis=1)
arm = [k for k in info if k.startswith('ARM_')][0]; bones = info[arm]
jb = {n: b for n, b in bones.items() if 'jaw' in n.lower() or 'chin' in n.lower()}
for n, b in jb.items(): print('BONE', n, np.round(b['head'], 4).tolist(), np.round(b['tail'], 4).tolist(), b['parent'], b['deform'])
groups = info['Head']['groups']; W = h['W']
gj = [i for i, g in enumerate(groups) if g.lower().startswith('def') and ('jaw' in g.lower() or 'chin' in g.lower())]
print('JAW GROUPS', [groups[i] for i in gj])
mov = mag > 0.3 * mag.max()
# fit d ~ theta * R90 (p - c) in (y,z): d_y = -th (z - cz), d_z = th (y - cy)  ->  linear in (th, th*cz, th*cy)
p = B[mov]; dd = d[mov]
A = np.zeros((2 * len(p), 3)); b = np.zeros(2 * len(p))
A[0::2] = np.c_[-p[:, 2], np.ones(len(p)), np.zeros(len(p))]; b[0::2] = dd[:, 1]
A[1::2] = np.c_[p[:, 1], np.zeros(len(p)), -np.ones(len(p))]; b[1::2] = dd[:, 2]
s, *_ = np.linalg.lstsq(A, b, rcond=None); th = s[0]; cz = s[1] / th; cy = s[2] / th
res = np.linalg.norm(A @ s - b) / np.sqrt(len(p))
chin = B[np.argmin(B[:, 2] + 10 * np.abs(B[:, 0] - 0.006) * 0 + (np.abs(B[:, 0] - 0.006) > 0.004) * 9)]
mid = np.abs(B[:, 0] - 0.006) < 0.003
print('IMPLIED hinge y,z', round(cy, 4), round(cz, 4), 'angle deg', round(np.degrees(th), 2), 'rms', round(res * 1000, 2), 'mm; max move mm', round(mag.max() * 1000, 2))
# midline profile: per vertex z (below the nose) y, move, jaw weight
wj = W[:, gj].sum(1) if gj else np.zeros(len(B))
for i in np.argsort(-B[mid][:, 2]):
    v = np.nonzero(mid)[0][i]
    if B[v, 2] < 1.395 and B[v, 1] < 0.03: print(f'MID z{B[v,2]:.4f} y{B[v,1]:.4f} move{mag[v]*1000:5.2f}mm dz{d[v,2]*1000:6.2f} dy{d[v,1]*1000:6.2f} wjaw{wj[v]:.2f}')
# side diagram of the midline slice
S = 700; z0, z1, y0, y1 = 1.30, 1.42, -0.07, 0.07
def P(y, z): return ((y - y0) / (y1 - y0) * S, (z1 - z) / (z1 - z0) * S)
im = Image.new('RGB', (S, S), (250, 250, 250)); dr = ImageDraw.Draw(im)
sl = np.abs(B[:, 0] - 0.006) < 0.004
for V_, c in ((B, (60, 60, 200)), (Jo, (220, 60, 60))):
    for q in V_[sl]: x, y = P(q[1], q[2]); dr.ellipse([x - 2, y - 2, x + 2, y + 2], fill=c)
for n, bn in jb.items():
    x, y = P(bn['head'][1], bn['head'][2]); dr.ellipse([x - 6, y - 6, x + 6, y + 6], outline=(0, 150, 0), width=2); dr.text((x + 8, y), n, fill=(0, 120, 0))
x, y = P(cy, cz); dr.ellipse([x - 6, y - 6, x + 6, y + 6], outline=(200, 0, 200), width=2); dr.text((x + 8, y), 'implied hinge', fill=(150, 0, 150))
dr.text((5, 5), 'midline slice: blue basis, red jawOpen (camera on +x, face to the left)', fill=(0, 0, 0))
im.save(OUTP); print('SAVED', OUTP)
