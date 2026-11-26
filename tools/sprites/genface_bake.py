#!/usr/bin/env python3
"""models r8 cast (Max, 2026-11-24): bake an EDITED NEUTRAL front (PixelLab edit of work/gs/<tag>_front.png) back into a grafted
head (graft_head.py output), so the head's resting face is the edited one (e.g. Max: the generated eyes were solid black blobs;
the edit gives white eye whites + brown irises, a softer mouth). Only the front-most voxel of each changed (row, column) cell is
recoloured; colours snap to the graft palette (new entries added when > 48 off); light neutral cells in the eye band snap to the
graft's fixed --white entry. Optional --ears: brown texture shading on the sides of the head (generated ear / temple shadows)
-> the face skin colour. Rewrites engine/src/core/heromodels/faces/gen_<tag>.js and work/graft_<tag>.{npz,json} (the originals
are kept as work/graft_<tag>_prebake.*), then re-run genface_front.py <tag> for the state edits.
  genface_bake.py <tag> <edited front png> [--ears]
"""
import argparse, base64, json, shutil
from pathlib import Path
import numpy as np
from PIL import Image
import sys
sys.path.insert(0, str(Path(__file__).parent))
from graft_head import oklab, is_skin, lum

ROOT = Path(__file__).resolve().parents[2]
W = ROOT / 'engine/out/review/chars3d_r7/face_r8/work'
OUTJS = ROOT / 'engine/src/core/heromodels/faces'
H = 0.4


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('tag'); ap.add_argument('edit'); ap.add_argument('--ears', action='store_true')
    ap.add_argument('--band', default='81.0,88.5', help='eye band (head-space y) for the white snap')
    ap.add_argument('--hair_sigma', type=float, default=0, help='smooth the hair volume (gaussian sigma in voxels; 0 = off): no single-voxel spikes')
    ap.add_argument('--skin_flat', type=float, default=0, help='skin voxels within this OKLab distance of the main skin colour -> that colour (no baked shading stripes on the sculpt sides); 0 = off')
    ap.add_argument('--hair_erode', type=int, default=0, help='peel N voxels off the outside of the hair (slimmer, closer-cut hair); the fringe over the face front is kept')
    ap.add_argument('--side_trim', type=float, default=0, help='with --hair_erode: drop hair beyond |z| > this below y 90 (close-cut sides)')
    ap.add_argument('--back_env', default='', help='cx,cy,rx,ry,rz: behind x < cx everything outside this ellipsoid goes (a shorter back of the head / hair)')
    ap.add_argument('--skin_to', default='', help='recolour the main skin colour (and grey-brown low-chroma skin shading, e.g. texture shadow under the jaw) to this cast skin hex')
    ap.add_argument('--hair_majority', action='store_true', help='r8f: scalp / skin specks inside the hair (temple hairline) -> hair when most neighbours are hair; darker skin shading behind the ear (nape) -> the main skin')
    ap.add_argument('--jaw', default='', help='r8f: x0,y0,x1,y1 jaw line (chin front -> under the ear): skin below it, outside a neck column of radius --neck_r at x --neck_x, is cut (no neck block behind the jaw)')
    ap.add_argument('--neck_r', type=float, default=3.4); ap.add_argument('--neck_x', type=float, default=0.2)
    ap.add_argument('--nape', default='', help='r8f: ytop,xtop,ybot,xbot: the back of the head / hair curves in to the nape (x_min(y) = xbot + (xtop - xbot) sqrt((y - ybot) / (ytop - ybot))); exposed cut = hair above --nape_hair, skin below')
    ap.add_argument('--nape_hair', type=float, default=83.0)
    ap.add_argument('--nape_z', type=lambda v: [float(t) for t in v.split(',')], default=[4.0, 10.5], help='nape half width at the bottom, top of the taper')
    ap.add_argument('--hair_thr', type=float, default=0.5, help='hair smoothing threshold (higher = slimmer)')
    a = ap.parse_args(); tag = a.tag
    if not (W / f'graft_{tag}_prebake.npz').exists():
        for ext in ('npz', 'json'): shutil.copy(W / f'graft_{tag}.{ext}', W / f'graft_{tag}_prebake.{ext}')
    d = np.load(W / f'graft_{tag}_prebake.npz'); meta = json.load(open(W / f'graft_{tag}_prebake.json'))
    Q = d['Q'].astype(np.int32).copy(); pal = [tuple(int(v) for v in p) for p in d['pal']]; i0, j0, k0 = int(d['i0']), int(d['j0']), int(d['k0'])
    G = json.load(open(W / 'gs' / f'{tag}_front.json'))
    from genface_front import J1 as FJ1, J0 as FJ0, K1 as FK1, K0 as FK0, OX as FOX, OY as FOY   # the front of the PRE-bake head (the edit was made on it)
    base = np.zeros((64, 64, 4), int); hit0 = Q > 0; fi0 = np.where(hit0.any(0), Q.shape[0] - 1 - np.argmax(hit0[::-1], 0), -1)
    for j in range(FJ0, FJ1 + 1):
        for k in range(FK0, FK1 + 1):
            i = fi0[j - j0, k - k0]
            if i >= 0: base[FOY + (FJ1 - j), FOX + (FK1 - k)] = (*pal[Q[i, j - j0, k - k0] - 1], 255)
    ed = np.array(Image.open(a.edit).convert('RGBA')).astype(int)
    white = meta.get('white'); wq = None
    if white:
        wc = tuple(int(white[i:i + 2], 16) for i in (1, 3, 5))
        wq = min(range(len(pal)), key=lambda q: sum((pal[q][c] - wc[c]) ** 2 for c in range(3)))
        if sum((pal[wq][c] - wc[c]) ** 2 for c in range(3)) > 12: pal.append(wc); wq = len(pal) - 1   # the graft had no white cells: add the fixed white entry (else whites snapped to the lightest skin)
    y0b, y1b = [float(v) for v in a.band.split(',')]
    P = np.array(pal, float)

    def snap(c, y):
        if wq is not None and y0b <= y <= y1b:
            o = oklab(np.array(c)[None])[0]
            if o[0] > 0.78 and abs(o[1]) < 0.03 and abs(o[2]) < 0.03: return wq
        dd = ((P - np.array(c)) ** 2).sum(1); q = int(dd.argmin())
        if dd[q] <= 48: return q
        pal.append(tuple(int(v) for v in c)); return len(pal) - 1

    SKQ = Counter_mode(Q, pal, j0, i0)
    hit = Q > 0; nx = Q.shape[0]; fi = np.where(hit.any(0), nx - 1 - np.argmax(hit[::-1], 0), -1)
    n = 0
    for py in range(64):
        for px in range(64):
            if base[py, px, 3] < 128 or ed[py, px, 3] < 128: continue
            if np.abs(ed[py, px, :3] - base[py, px, :3]).sum() < 12: continue
            j = G['J1'] - (py - G['OY']); k = G['K1'] - (px - G['OX'])
            jj, kk = j - j0, k - k0; i = fi[jj, kk]
            if i < 0: continue
            q = snap(tuple(ed[py, px, :3]), (j + 0.5) * H)
            P = np.array(pal, float); Q[i, jj, kk] = q + 1; n += 1
            for di in range(1, 5):   # the voxels behind it show only on the sculpt's step sides: plain skin (no old eye / mouth colours peeking out in a state)
                if i - di >= 0 and Q[i - di, jj, kk] > 0: Q[i - di, jj, kk] = SKQ + 1
    ne = 0
    if a.ears:   # brown shading on the head sides (generated ear / temple shadows: darker than the skin, warm, not hair) -> the face's base skin
        skinq = Counter_mode(Q, pal, j0, i0)
        ii, jj, kk = np.nonzero(Q)
        x = (ii + i0 + 0.5) * H; y = (jj + j0 + 0.5) * H; z = (kk + k0 + 0.5) * H
        cols = np.array(pal)[Q[ii, jj, kk] - 1]
        Lk = oklab(cols)[:, 0]
        brown = (lum(cols) > 38) & ((cols[:, 0] - cols[:, 2]) > 30) & (Lk < 0.78)
        sel = brown & (np.abs(z) > 6.6) & (x < 4.0) & (y < 95.0)
        notHair = lum(cols) >= 70
        sel |= notHair & (np.abs(z) > 6.6) & (x < 3.0) & (y < 91.0) & (y > 79.0)                       # the whole ear / temple patch: one clean skin (no speckle)
        sel |= ~notHair & (np.abs(z) > 6.6) & (x > -1.2) & (x < 3.0) & (y < 87.6) & (y > 79.0)          # stray hair voxels over the ear (dark speckle) -> skin
        Q[ii[sel], jj[sel], kk[sel]] = skinq + 1; ne = int(sel.sum())
        junk = notHair & ~is_skin(cols) & (((y < 81.6) & (x < 2.0)) | ((cols[:, 2] > cols[:, 0] + 10) & (x < 4.0)))                                          # collar / shirt remnants of the generated figure under the hair at the nape
        Q[ii[junk], jj[junk], kk[junk]] = 0; ne += int(junk.sum())
    if a.skin_flat > 0:
        sq = Counter_mode(Q, pal, j0, i0); base_l = oklab(np.array([pal[sq]]))[0]
        PL = oklab(np.array(pal)); near = (np.sqrt(((PL - base_l) ** 2).sum(1)) < a.skin_flat) & is_skin(np.array(pal))
        lut = np.arange(len(pal) + 1); lut[1:][near] = sq + 1; Q = lut[Q]
    if a.skin_to:
        tc = tuple(int(a.skin_to[i:i + 2], 16) for i in (1, 3, 5)); sq = Counter_mode(Q, pal, j0, i0)
        PL = oklab(np.array(pal)); ch = np.hypot(PL[:, 1], PL[:, 2])
        grey = is_skin(np.array(pal)) & (ch < 0.05) & (PL[:, 0] < 0.72)
        pal = list(pal); pal[sq] = tc
        for q in np.where(grey)[0]: pal[q] = tc
    nh = 0
    if a.hair_sigma > 0:   # round the hair volume: gaussian-smoothed occupancy of the hair, re-thresholded (spikes off, notches filled); skin / face untouched
        from scipy import ndimage as ndi
        PA = np.array(pal); hairq = np.array([lum(np.array(p, np.float32)[None])[0] < 70 for p in pal])
        occ = Q > 0; isH = occ & hairq[np.maximum(Q - 1, 0)]
        sm = ndi.gaussian_filter((occ).astype(np.float32), a.hair_sigma) > a.hair_thr
        zone = ndi.binary_dilation(isH, iterations=int(np.ceil(2 * a.hair_sigma))) & ~ndi.binary_dilation(occ & ~isH, iterations=2)
        rem = isH & ~sm & zone; addm = sm & ~occ & zone
        Q[rem] = 0
        ind = ndi.distance_transform_edt(~(Q > 0) | ~isH, return_distances=False, return_indices=True)
        Q[addm] = Q[ind[0], ind[1], ind[2]][addm]
        nh = int(rem.sum()) - int(addm.sum())
    if a.hair_erode > 0:
        from scipy import ndimage as ndi
        hairq = np.array([lum(np.array(p, np.float32)[None])[0] < 70 for p in pal]); occ = Q > 0; isH = occ & hairq[np.maximum(Q - 1, 0)]
        core = ndi.binary_erosion(occ, iterations=a.hair_erode)
        ii = np.arange(Q.shape[0])[:, None, None]; xx = (ii + i0 + 0.5) * H
        peel = isH & ~core & (xx < 5.0)
        if a.side_trim > 0:   # hair flaring out beside / behind the ears (wider than the head) goes: a close-cut side
            jj0 = np.arange(Q.shape[1])[None, :, None]; kk0 = np.arange(Q.shape[2])[None, None, :]
            peel |= isH & (np.abs((kk0 + k0 + 0.5) * H) > a.side_trim) & ((jj0 + j0 + 0.5) * H < 90.0)
            peel |= occ & (np.abs((kk0 + k0 + 0.5) * H) > a.side_trim) & ((jj0 + j0 + 0.5) * H < 90.0) & (xx < -1.6)   # whatever sticks out behind the ears
        Q[peel] = 0
        occ = Q > 0; isH = occ & hairq[np.maximum(Q - 1, 0)]; surf = occ & ~ndi.binary_erosion(occ)
        jj = np.arange(Q.shape[1])[None, :, None]; yy = (jj + j0 + 0.5) * H
        kk3 = np.arange(Q.shape[2])[None, None, :]; zz = (kk3 + k0 + 0.5) * H; earz = (np.abs(zz) > 6.4) & (yy < 89.6) & (xx > -4.2)
        scalp = surf & ~isH & ~earz & (((xx < 4.6) & (yy > 89.0)) | ((xx < -4.2) & (yy > 82.0)))   # scalp skin uncovered by the peel -> hair
        ind = ndi.distance_transform_edt(~isH, return_distances=False, return_indices=True)
        Q[scalp] = Q[ind[0], ind[1], ind[2]][scalp]
        lab, nl = ndi.label(Q > 0); 
        if nl > 1: sz = ndi.sum(Q > 0, lab, range(1, nl + 1)); Q[lab != 1 + int(np.argmax(sz))] = 0
    if a.back_env:
        from scipy import ndimage as ndi
        cx, cy, rx, ry, rz = [float(v) for v in a.back_env.split(',')]
        ii = np.arange(Q.shape[0])[:, None, None]; jj = np.arange(Q.shape[1])[None, :, None]; kk = np.arange(Q.shape[2])[None, None, :]
        xx = (ii + i0 + 0.5) * H; yy = (jj + j0 + 0.5) * H; zz = (kk + k0 + 0.5) * H
        out = (xx < cx) & (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + (zz / rz) ** 2 > 1)
        Q[out & (Q > 0)] = 0
        hairq = np.array([lum(np.array(p, np.float32)[None])[0] < 70 for p in pal]); occ = Q > 0; isH = occ & hairq[np.maximum(Q - 1, 0)]
        surf = occ & ~ndi.binary_erosion(occ); bare = surf & ~isH & (xx < cx) & (yy > 80.0)   # cut faces inside the head: hair colour
        ind = ndi.distance_transform_edt(~isH, return_distances=False, return_indices=True); Q[bare] = Q[ind[0], ind[1], ind[2]][bare]
    if a.hair_majority:
        from scipy import ndimage as ndi
        PA = np.array(pal); hairq = np.array([lum(np.array(p, np.float32)[None])[0] < 70 for p in pal]); skq = is_skin(PA)
        ii = np.arange(Q.shape[0])[:, None, None]; jj = np.arange(Q.shape[1])[None, :, None]
        xx = (ii + i0 + 0.5) * H; yy = (jj + j0 + 0.5) * H
        for _ in range(2):
            occ = Q > 0; isH = occ & hairq[np.maximum(Q - 1, 0)]
            fh = ndi.uniform_filter(isH.astype(np.float32), 3) / np.maximum(ndi.uniform_filter(occ.astype(np.float32), 3), 1e-3)
            spk = occ & ~isH & (fh > 0.5) & (yy > 86.5) & (xx < 4.6)
            ind = ndi.distance_transform_edt(~isH, return_distances=False, return_indices=True); Q[spk] = Q[ind[0], ind[1], ind[2]][spk]
        sq = Counter_mode(Q, pal, j0, i0); PL = oklab(PA)
        darkq = skq & (PL[:, 0] < 0.78) & ~hairq
        lut = np.arange(len(pal) + 1); occ = Q > 0
        nape = occ & darkq[np.maximum(Q - 1, 0)] & (xx < 1.0) & (yy < 86.0)
        Q[nape] = sq + 1
    if a.nape:
        from scipy import ndimage as ndi
        yt, xt_, yb, xb = [float(v) for v in a.nape.split(',')]
        ii = np.arange(Q.shape[0])[:, None, None]; jj = np.arange(Q.shape[1])[None, :, None]; kk = np.arange(Q.shape[2])[None, None, :]
        xx = (ii + i0 + 0.5) * H; yy = (jj + j0 + 0.5) * H; zz = (kk + k0 + 0.5) * H
        u = np.sqrt(np.clip((yy - yb) / (yt - yb), 0, 1))                       # 0 at the nape bottom -> 1 at the top of the taper
        rb = -xb + (-xt_ + xb) * u; rz = a.nape_z[0] + (a.nape_z[1] - a.nape_z[0]) * u   # back extent and half width shrink toward the neck
        cut = (Q > 0) & (yy < yt) & (xx < 1.0) & (((np.minimum(xx, 0) / rb) ** 2 + (zz / rz) ** 2) > 1) & (np.hypot(xx - a.neck_x, zz) > a.neck_r)
        Q[cut] = 0
        hairq = np.array([lum(np.array(p, np.float32)[None])[0] < 70 for p in pal]); occ = Q > 0; isH = occ & hairq[np.maximum(Q - 1, 0)]
        surf = occ & ~ndi.binary_erosion(occ); near = ndi.binary_dilation(cut, iterations=2) & surf
        ih = ndi.distance_transform_edt(~isH, return_distances=False, return_indices=True)
        hs = near & (yy > a.nape_hair) & ~isH; Q[hs] = Q[ih[0], ih[1], ih[2]][hs]
        sq = Counter_mode(Q, pal, j0, i0); sk = near & (yy <= a.nape_hair) & isH; Q[sk] = sq + 1
    if a.jaw:
        x0, y0, x1, y1 = [float(v) for v in a.jaw.split(',')]
        ii = np.arange(Q.shape[0])[:, None, None]; jj = np.arange(Q.shape[1])[None, :, None]; kk = np.arange(Q.shape[2])[None, None, :]
        xx = (ii + i0 + 0.5) * H; yy = (jj + j0 + 0.5) * H; zz = (kk + k0 + 0.5) * H
        t = np.clip((xx - x0) / (x1 - x0), 0, 1); yj = y0 + (y1 - y0) * (t ** 0.8)
        hairq = np.array([lum(np.array(p, np.float32)[None])[0] < 70 for p in pal]); occ = Q > 0; isH = occ & hairq[np.maximum(Q - 1, 0)]
        cut = occ & ~isH & (yy < yj) & (np.hypot(xx - a.neck_x, zz) > a.neck_r)
        Q[cut] = 0
        from scipy import ndimage as ndi
        lab, nl = ndi.label(Q > 0)
        if nl > 1: sz = ndi.sum(Q > 0, lab, range(1, nl + 1)); Q[lab != 1 + int(np.argmax(sz))] = 0
    used = sorted(set(np.unique(Q)) - {0}); remap = np.zeros(max(used) + 1, np.int32)
    for q, u in enumerate(used): remap[u] = q + 1
    Q = remap[Q]; palA = np.array([pal[u - 1] for u in used], np.uint8)
    hexes = ['#%02x%02x%02x' % tuple(p) for p in palA]
    meta['palette'] = hexes; meta['hair'] = [q for q, p in enumerate(palA) if lum(p[None].astype(np.float32))[0] < 70]
    meta['baked'] = dict(edit=str(a.edit), cells=n, ears=ne)
    nxx, ny, nz = Q.shape
    flat = np.transpose(Q, (2, 1, 0)).reshape(-1).astype(np.int32)
    runs = []; v0 = flat[0]; c0 = 0
    for v in flat:
        if v == v0 and c0 < 255: c0 += 1; continue
        runs += [v0, c0]; v0, c0 = v, 1
    runs += [v0, c0]
    b64 = base64.b64encode(np.array(runs, np.uint8).tobytes()).decode()
    (OUTJS / f'gen_{tag}.js').write_text('// generated by tools/sprites/graft_head.py + genface_bake.py (models r8 cast): grafted head lattice, RLE (value, run) bytes, value 0 = empty, q = palette[q - 1]\nexport default ' + json.dumps({**meta, 'rle': b64}) + ';\n')
    json.dump(meta, open(W / f'graft_{tag}.json', 'w'), indent=1)
    np.savez_compressed(W / f'graft_{tag}.npz', Q=Q.astype(np.uint8), pal=palA, i0=i0, j0=j0, k0=k0)
    print(json.dumps(dict(tag=tag, cells=n, ears=ne, hair_net_removed=nh, colours=len(hexes))))


def Counter_mode(Q, pal, j0, i0):
    """palette index (0-based) of the most common skin colour on the face front"""
    vals, cnt = np.unique(Q[Q > 0], return_counts=True); best = None
    for v, c in sorted(zip(vals, cnt), key=lambda t: -t[1]):
        if is_skin(np.array(pal[v - 1])[None])[0]: best = v - 1; break
    return best


if __name__ == '__main__':
    main()
