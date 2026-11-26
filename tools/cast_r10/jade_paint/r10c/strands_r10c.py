#!/usr/bin/env python3
"""r10c Jade: hair strands painted skin colour -> hair colour (PAINT ONLY; occupancy asserted unchanged).

strands_r10c.py <in rawgrid npz> <out npz> [--map png] [--thr 2.5]
Fringe strands hang as thin sheets in front of the forehead/cheeks (front at z ~103 vs forehead ~96, with an air gap).
The native bake painted parts of them skin. Face baseline zface(x,y) = normalised-gaussian fill of the front depth of
solid skin columns (no gap behind the first voxel). Any voxel in the head box with z > zface + thr that is skin-/brown-
coloured (not hair) is a strand voxel -> takes the colour of the nearest hair voxel in the same sheet. Nose/lips are
excluded by a keep-out (central strip below the brows; everything below y 448 = chin/neck/headphones). 520 P1 grid indices.
"""
import sys, json, argparse
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--map'); ap.add_argument('--thr', type=float, default=2.5)
a = ap.parse_args()
z = np.load(a.inp); occ = z['occ']; rgb = z['rgb'].copy()
X, Y, Z = occ.shape
x0, x1, y0, y1 = 50, 140, 436, 500                  # head front box
sub = occ[x0:x1, y0:y1]; col = rgb[x0:x1, y0:y1].astype(int)
has = sub.any(2)
zf = np.where(has, Z - 1 - np.argmax(sub[:, :, ::-1], axis=2), 0)
xi, yi = np.nonzero(has)
F = np.zeros(has.shape + (3,), int); F[xi, yi] = col[xi, yi, zf[xi, yi]]


def is_hair(c):
    m = c.mean(-1); return (m < 72) & (c.max(-1) - c.min(-1) < 40)


def is_skinish(c):  # skin, pink, tan or brownish (warm), i.e. anything warm that is not hair
    return ~is_hair(c) & ((c[..., 0] - c[..., 2]) > 10)


# solid columns: first 4 voxels behind the front all occupied
solid = has.copy()
for k in range(1, 5):
    zz = np.clip(zf - k, 0, Z - 1)
    solid &= sub[np.arange(sub.shape[0])[:, None], np.arange(sub.shape[1])[None, :], zz]
base = solid & is_skinish(F)
w = ndi.gaussian_filter(base.astype(float), 3.0)
zface = ndi.gaussian_filter(np.where(base, zf, 0).astype(float), 3.0) / np.maximum(w, 1e-6)
zface[w < 0.02] = 1e9
# keep-out: nose + lips + eyes-to-chin centre strip (real face relief)
KX = slice(84 - x0, 99 - x0); KY = slice(436 - y0, 470 - y0)
keep = np.zeros(has.shape, bool); keep[KX, KY] = True
keep[:, :448 - y0] = True                                  # chin, neck, headphones: not strands

zz = np.arange(Z)[None, None, :]
front = sub & (zz > zface[..., None] + a.thr) & ~keep[..., None]
target = front & is_skinish(col)
hairsrc = sub & is_hair(col) & ((col[..., 0] - col[..., 2]) < 8)      # neutral hair only (no brown cast)
_, ind = ndi.distance_transform_edt(~hairsrc, return_indices=True)
t = np.nonzero(target)
dist = np.sqrt(sum((ind[i][t] - t[i]) ** 2 for i in range(3)))
newc = col[ind[0][t], ind[1][t], ind[2][t]]
far = dist > 6
newc[far] = np.median(col[hairsrc & front], 0) if (hairsrc & front).any() else (40, 38, 42)
col[t] = newc
rgb[x0:x1, y0:y1] = col.astype(np.uint8)
rep = dict(changed=int(len(t[0])), far_from_hair=int(far.sum()), thr=a.thr,
           x=[int(t[0].min() + x0), int(t[0].max() + x0)] if len(t[0]) else None,
           y=[int(t[1].min() + y0), int(t[1].max() + y0)] if len(t[0]) else None)
np.savez_compressed(a.out, **{k: z[k] for k in z.files if k != 'rgb'}, rgb=rgb)
if a.map:   # front map with changed columns outlined
    S = 10; tm = target.any(2)
    im = Image.new('RGB', ((x1 - x0) * S, (y1 - y0) * S), (206, 206, 202)); d = ImageDraw.Draw(im)
    for i in range(x1 - x0):
        for j in range(y1 - y0):
            if has[i, j]:
                px, py = i * S, (y1 - y0 - 1 - j) * S
                d.rectangle([px, py, px + S - 1, py + S - 1], fill=tuple(int(v) for v in F[i, j]))
                if tm[i, j]:
                    d.rectangle([px, py, px + S - 1, py + S - 1], outline=(255, 0, 0))
    for j in range(0, y1 - y0, 5): d.text((2, (y1 - y0 - 1 - j) * S), str(j + y0), fill=(255, 0, 0))
    for i in range(0, x1 - x0, 5): d.text((i * S, 2), str(i + x0), fill=(0, 160, 255))
    im.save(a.map)
print(json.dumps(rep))
