"""Neck profile curves of a built glb at rest (Body + CharlieBody welded): per height, front z, back z, width, perimeter.
usage: profile.py GLB [GLB2 ...]"""
import sys, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/dock')
import glbpose as g; from necklib import neck_loop
for path in sys.argv[1:]:
    D = g.load(path, meshes=['Body', 'CharlieBody']); Vs, Fs, o = [], [], 0
    for n in ('Body', 'CharlieBody'):
        for p in D['meshes'].get(n, []):
            if p['mat'] in ('Charlie_Denim_Proxy',): continue
            Vs.append(p['V']); Fs.append(p['F']+o); o += len(p['V'])
    V = np.vstack(Vs); F = np.vstack(Fs); print(path.split('/')[-1])
    rows = []
    for h in np.arange(1.30, 1.3801, 0.005):
        l = neck_loop(V, F, h, xmax=0.09); rows.append((h, l['zf'], l['zb'], l['w'], l['per']))
    R = np.array(rows)
    for k, (h, zf, zb, w, per) in enumerate(R):
        d2 = '' if k in (0, len(R)-1) else ' d2(zf) %+.1f d2(zb) %+.1f d2(w) %+.1f mm' % tuple((R[k-1, c]-2*R[k, c]+R[k+1, c])*1000 for c in (1, 2, 3))
        print('  y %.3f zf %5.1f zb %5.1f w %5.1f per %5.1f cm%s' % (h, zf*100, zb*100, w*100, per*100, d2))
