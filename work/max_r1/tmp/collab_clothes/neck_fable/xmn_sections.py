# radial-plane sections of the neck: head (black), placed MPFB (red, from a dump), candidate MaxBody+NeckTop (blue). usage: xmn_sections.py TAG OUT.png [dump.npz]
import sys, numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
TAG, OUT = sys.argv[1:3]; D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/neck_fable/'
g = GLB(D + 'build/%s.glb' % TAG); bl = lambda X: np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1); tms = {}
for m in g.J['meshes']:
    if m['name'] in ('Body', 'MaxBody', 'MaxNeckTop'):
        pr = m['primitives'][0]; tms[m['name']] = trimesh.Trimesh(bl(g.get(pr['attributes']['POSITION']).astype(float)), g.get(pr['indices']).reshape(-1, 3), process=False)
red = None
if len(sys.argv) > 3: d = np.load(sys.argv[3]); red = trimesh.Trimesh(d['Ms'], d['BF'], process=False)
c0 = np.array([0.001, 0.0129, 0]); angs = (90, 0, 45, 135, 60, 120)
fig, ax = plt.subplots(2, 3, figsize=(30, 16))
for a, ang in zip(ax.ravel(), angs):
    dirv = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang)), 0]); n = np.array([-dirv[1], dirv[0], 0])
    for tm, col, lw in ((red, 'r', 0.8), (tms['Body'], 'k', 1.5), (tms.get('MaxNeckTop'), 'g', 1.5), (tms['MaxBody'], 'b', 1.5)):
        if tm is None: continue
        s = tm.section(plane_origin=c0, plane_normal=n)
        if s is None: continue
        for en in s.entities:
            p = s.vertices[en.points]; a.plot((p - c0) @ dirv, p[:, 2], col, lw=lw)
    a.set_title('%s radial plane %d deg (90 = sagittal, right = back/left side)' % (TAG, ang)); a.set_xlim(-0.11, 0.11); a.set_ylim(1.27, 1.41); a.set_aspect('equal'); a.grid(True)
    a.set_xticks(np.arange(-0.11, 0.111, 0.01)); a.set_yticks(np.arange(1.27, 1.411, 0.01)); a.tick_params(labelsize=7)
plt.tight_layout(); plt.savefig(OUT, dpi=55)
