#!/usr/bin/env python3
"""r10d Jade: eye whites -> white (PAINT ONLY; occupancy asserted unchanged, only listed sclera voxels change).

eyes_r10d.py <in npz (r10c_520)> <in rawgrid npz> <out npz> <out rawgrid npz> [--gain 1.0]
Sclera = front voxel of each column in the eye openings (rows y 465-466; lash rows above, lower lid row 464 below) that sits
in the eye recess (front z <= 90) and is not iris/lash (lum >= 95) and not lid skin (r-b <= 36). The candidate list was read
off the front map (map_jade_eyes.png) and is asserted against those rules so a changed base fails loudly.
Target = mean of Max's and Charlie's r10 sclera voxels (measured, see models_r7.md "## r10d eyes"), with a small per-voxel
spread following the old bake's lightness so the inner corners stay a touch dimmer (as on Max/Charlie).
"""
import argparse, json
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('inraw'); ap.add_argument('out'); ap.add_argument('outraw')
ap.add_argument('--gain', type=float, default=1.0)
a = ap.parse_args()
TARGET = np.array([227.6, 212.1, 199.3])          # Max+Charlie sclera mean (lum 213, r-b +28)
SCLERA = [  # (x, y) 520 P1 grid; image-left eye (her right) then image-right eye
    (73, 465), (74, 465), (73, 466), (74, 466), (80, 465), (81, 465),
    (96, 465), (101, 465), (102, 465), (101, 466), (102, 466),
]
z = np.load(a.inp); occ = z['occ']; rgb = z['rgb'].copy(); Z = occ.shape[2]
r = np.load(a.inraw); assert (r['occ'] == occ).all() and (r['rgb'] == z['rgb']).all()
rows = []
for x, y in SCLERA:
    k = Z - 1 - int(np.argmax(occ[x, y, ::-1])); v = rgb[x, y, k].astype(float); lum = v.mean()
    assert k <= 90 and lum >= 95 and v[0] - v[2] <= 36, (x, y, k, v)
    s = np.clip(0.93 + 0.13 * (lum - 100) / 75, 0.93, 1.06) * a.gain
    new = np.clip(TARGET * s, 0, 255).round().astype(np.uint8)
    rows.append(dict(x=x, y=y, z=k, old=v.astype(int).tolist(), new=new.tolist())); rgb[x, y, k] = new
np.savez_compressed(a.out, **{k: z[k] for k in z.files if k != 'rgb'}, rgb=rgb)
np.savez_compressed(a.outraw, **{k: r[k] for k in r.files if k != 'rgb'}, rgb=rgb)
chk = np.load(a.out); assert (chk['occ'] == occ).all()
d = (chk['rgb'] != z['rgb']).any(-1); assert d.sum() == len(SCLERA)
new = np.array([q['new'] for q in rows]); old = np.array([q['old'] for q in rows])
print(json.dumps(dict(changed=int(d.sum()), old_mean=old.mean(0).round(1).tolist(), new_mean=new.mean(0).round(1).tolist(), voxels=rows)))
