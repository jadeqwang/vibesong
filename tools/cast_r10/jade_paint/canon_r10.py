#!/usr/bin/env python3
"""r10 Jade canon touch-up (PAINT ONLY: occupancy is asserted unchanged, head/face voxels untouched).

canon_r10.py <in.npz> <out.npz> [--report json]
 1. front chest: ghost dot on her RIGHT chest (-x; old Hunyuan print that canon_paint left as a pale smudge) -> cream.
 2. front chest: her LEFT chest dot (+x) -> one clean flat pale-blue disc (was a dot with a white squiggle in it).
 3. jacket back: ghost halo / beige half-disc above the big dot and ghost letters in the band behind it (left over from
    the r9b/r9c dot + text moves) -> flat cream, between the sleeve bands, collar to hem. Dot, RARE EARTH, seams kept.
All indices are on the 520 P1 grid (194 x 527 x 118; +x = her left, +z = facing).
"""
import sys, json
import numpy as np

src, dst = sys.argv[1:3]
z = np.load(src)
occ = z['occ']; rgb = z['rgb'].copy()
X, Y, Z = occ.shape
assert (X, Y, Z) == (194, 527, 118), occ.shape
zb = np.argmax(occ, axis=2); zf = Z - 1 - np.argmax(occ[:, :, ::-1], axis=2); has = occ.any(2)
rep = {}


def shell(x0, x1, y0, y1, side, depth=3):
    """indices of the outer shell voxels (within depth of the first hit) in the box, front or back."""
    out = []
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if not has[x, y]:
                continue
            if side == 'f':
                zz = np.arange(max(0, zf[x, y] - depth + 1), zf[x, y] + 1)
            else:
                zz = np.arange(zb[x, y], min(Z, zb[x, y] + depth))
            zz = zz[occ[x, y, zz]]
            out += [(x, y, k) for k in zz]
    return np.array(out, int)


def light(c):
    return c.min(1) > 195


def bluish(c):
    return (c[:, 2] - c[:, 0]) > 4


# ---- 1. her right chest ghost dot
S = shell(48, 74, 383, 405, 'f')
c = rgb[S[:, 0], S[:, 1], S[:, 2]].astype(int)
ring = (np.hypot(S[:, 0] - 61, S[:, 1] - 394) > 11) & light(c) & ~bluish(c)
cream_f = np.median(c[ring], 0).astype(np.uint8)
inner = np.hypot(S[:, 0] - 61, (S[:, 1] - 394) * 0.95) <= 10.5
tgt = S[inner & (c.min(1) > 150)]
rgb[tgt[:, 0], tgt[:, 1], tgt[:, 2]] = cream_f
rep['right_chest_ghost'] = dict(n=int(len(tgt)), cream=cream_f.tolist())

# ---- 2. her left chest dot -> clean disc
S = shell(100, 136, 380, 408, 'f')
c = rgb[S[:, 0], S[:, 1], S[:, 2]].astype(int)
blue = (c[:, 2] - c[:, 0]) > 18
B = S[blue]
# only the main blob near (117, 392)
B = B[np.hypot(B[:, 0] - 117, B[:, 1] - 392) < 12]
cx, cy = B[:, 0].mean(), B[:, 1].mean()
cols = np.unique(B[:, :2], axis=0)
r = np.sqrt(len(cols) / np.pi) + 0.3
sat = c[blue][np.hypot(S[blue][:, 0] - 117, S[blue][:, 1] - 392) < 12]
dotc = np.median(sat[(sat[:, 2] - sat[:, 0]) > np.percentile(sat[:, 2] - sat[:, 0], 50)], 0).astype(np.uint8)
ringm = (np.hypot(S[:, 0] - cx, S[:, 1] - cy) > r + 3) & light(c) & ~bluish(c)
cream_f2 = np.median(c[ringm], 0).astype(np.uint8)
d = np.hypot(S[:, 0] - cx, S[:, 1] - cy)
indisc = d <= r
halo = (d > r) & (d <= r + 3) & (c.min(1) > 150)
rgb[S[indisc, 0], S[indisc, 1], S[indisc, 2]] = dotc
rgb[S[halo, 0], S[halo, 1], S[halo, 2]] = cream_f2
rep['left_chest_dot'] = dict(centre=[round(float(cx), 1), round(float(cy), 1)], r=round(float(r), 2), colour=dotc.tolist(),
                             n_disc=int(indisc.sum()), n_halo=int(halo.sum()))

# ---- 3. jacket back between the sleeve bands
S = shell(50, 140, 335, 425, 'b', depth=3)
c = rgb[S[:, 0], S[:, 1], S[:, 2]].astype(int)
bl = (c[:, 2] - c[:, 0]) > 40                                  # the big dot
Bd = S[bl]
dcx, dcy = np.median(Bd[:, 0]), np.median(Bd[:, 1])
dr = np.sqrt(len(np.unique(Bd[:, :2], axis=0)) / np.pi)
orange = (c[:, 0] - c[:, 2]) > 60
dist = np.hypot(S[:, 0] - dcx, S[:, 1] - dcy)
keep = bl | orange | (c.min(1) <= 195) | (dist <= dr + 0.5)    # dot, bands, text, seams, folds
cand = ~keep
cream_b = np.median(c[cand & (dist > dr + 14)], 0).astype(np.uint8)
dev = np.abs(c - cream_b.astype(int)).max(1)
fix = cand & (dev > 0)
rgb[S[fix, 0], S[fix, 1], S[fix, 2]] = cream_b
rep['back'] = dict(dot_centre=[float(dcx), float(dcy)], dot_r=round(float(dr), 2), cream=cream_b.tolist(), n=int(fix.sum()))

# ---- guards: occupancy identical; nothing above the collar (head / face / pencils) touched
chg = (rgb != z['rgb']).any(-1) & occ
iy = np.argwhere(chg)[:, 1]
assert iy.max() <= 425, iy.max()
rep['changed'] = int(chg.sum()); rep['changed_y'] = [int(iy.min()), int(iy.max())]
np.savez_compressed(dst, **{k: z[k] for k in z.files if k != 'rgb'}, rgb=rgb)
print(json.dumps(rep))
if len(sys.argv) > 4 and sys.argv[3] == '--report':
    json.dump(rep, open(sys.argv[4], 'w'), indent=1)
