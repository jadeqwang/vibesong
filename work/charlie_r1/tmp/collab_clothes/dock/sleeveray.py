"""Front-orthographic ray probe of the posed sleeve (xcc_mb*): which mesh/material is hit first around the left sleeve hem.
Writes an image: tee grey, body materials coloured. usage: sleeveray.py GLB OUT.png [shot=xcc_close_front] [side=L|R|N(neck)] [view=front|side]"""
import sys, json, numpy as np, trimesh
sys.path.insert(0, '.')
import glbpose as g
from PIL import Image
glb, out = sys.argv[1:3]; sn = sys.argv[3] if len(sys.argv) > 3 else 'xcc_close_front'
side = sys.argv[4] if len(sys.argv) > 4 else 'L'; view = sys.argv[5] if len(sys.argv) > 5 else 'front'
D = g.load(glb); pose = {} if sn == 'rest' else [x for x in json.load(open('male/shots_jc_mbb20.json')) if x['name'] == sn][0]['pose']
R = g.posed(D, pose)
cols = {'JadeSkinPaint_Neck': (255, 0, 0), 'JadeSkinPaint': (255, 120, 120), 'XCC_Tee': (90, 90, 90), 'JadeSkinPaint_XccArm': (230, 150, 110), 'Charlie_Charcoal_Proxy': (20, 20, 160),
        'JadeSkinPaint_XccNeck': (230, 230, 0), 'Charlie_Charcoal_XccNeck': (0, 160, 0), 'Charlie_Denim_Proxy': (0, 200, 200)}
Vs, Fs, C, o = [], [], [], 0
for n, m, V, F in R:
    if n not in ('CharlieBody', 'suit04_tee', 'Body'): continue
    Vs.append(V); Fs.append(F+o); C += [cols.get(m, (255, 0, 255))]*len(F); o += len(V)
M = trimesh.Trimesh(np.vstack(Vs), np.vstack(Fs), process=False); C = np.array(C)
jp = g.joint_pos(D, pose); c = jp['Neck'] + [0, -0.03, 0] if side == 'N' else jp['RightHand'] + [0, 0.03, 0] if side == 'H' else (jp[('Left' if side == 'L' else 'Right')+'Arm'] + jp[('Left' if side == 'L' else 'Right')+'ForeArm'])/2
S = 0.16; n = 220; u = np.linspace(-S/2, S/2, n)
X, Y = np.meshgrid(u, -u)
if view == 'front': org = np.c_[c[0]+X.ravel(), c[1]+Y.ravel(), np.full(n*n, 1.0)]; d = np.tile([0, 0, -1.0], (n*n, 1))
else: sg = 1 if side == 'L' else -1; org = np.c_[np.full(n*n, sg*1.0), c[1]+Y.ravel(), c[2]-sg*X.ravel()]; d = np.tile([-sg, 0, 0.0], (n*n, 1))
loc, ri, ti = M.ray.intersects_location(org, d, multiple_hits=True)
img = np.full((n*n, 3), 210, np.uint8); best = np.full(n*n, np.inf)
dist = np.einsum('ij,ij->i', loc-org[ri], d[ri])
for r_, t_, d_ in zip(ri, ti, dist):
    if d_ < best[r_]: best[r_] = d_; img[r_] = C[t_]
Image.fromarray(img.reshape(n, n, 3)).resize((440, 440), Image.NEAREST).save(out); print('SLEEVERAY', out)
