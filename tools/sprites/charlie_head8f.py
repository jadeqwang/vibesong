#!/usr/bin/env python3
"""models r8f (Charlie): the head SHAPE of one graft (Hunyuan on the anime sheet's head close-up, graft_head.py -> <shape tag>) with the
FACE of another (the r8e front, <face tag>_front.png: eyes, brows, mouth, nose shade, the same lattice rows / columns as its states).

  charlie_head8f.py <shape tag> <face tag> [--out charlie_f]
Recolours the shape graft: skin -> the r8e face skin (one tone + the graft's cheek blush), hair -> near-black (lightness kept), the
r8e features painted on the front-most voxel of each (row, column) inside the face window; writes faces/gen_<out>.js (+ work npz /
json / png) and faces/genstates_<out>.js (= the face tag's states with their colours carried as extraPalette entries).
"""
import argparse, base64, json
from pathlib import Path
import numpy as np
from PIL import Image
import sys
sys.path.insert(0, str(Path(__file__).parent))
from graft_head import oklab, is_skin, lum

ROOT = Path(__file__).resolve().parents[2]
W = ROOT / 'engine/out/review/chars3d_r7/face_r8/work'; F = ROOT / 'engine/src/core/heromodels/faces'


def rle(Q):
    flat = np.transpose(Q, (2, 1, 0)).reshape(-1).astype(np.int32); runs = []; v0 = flat[0]; c0 = 0
    for v in flat:
        if v == v0 and c0 < 255: c0 += 1; continue
        runs += [int(v0), c0]; v0, c0 = v, 1
    runs += [int(v0), c0]; return base64.b64encode(np.array(runs, np.uint8).tobytes()).decode()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('shape'); ap.add_argument('face'); ap.add_argument('--out', default='charlie_f')
    ap.add_argument('--hair', default='#211a17'); ap.add_argument('--cols', type=int, default=19, help='half width (px) of the feature window')
    ap.add_argument('--rows', default='16,56'); ap.add_argument('--taper', type=float, default=0.18); a = ap.parse_args()
    d = np.load(W / f'graft_{a.shape}.npz'); Q = d['Q'].astype(np.int32); pal = d['pal'].astype(int); i0, j0, k0 = int(d['i0']), int(d['j0']), int(d['k0'])
    meta = json.load(open(W / f'graft_{a.shape}.json')); H = meta['h']
    G = json.load(open(W / 'gs' / f'{a.face}_front.json')); fr = np.array(Image.open(W / 'gs' / f'{a.face}_front.png').convert('RGBA')).astype(int)
    nx, ny, nz = Q.shape
    # r8e skin = median of its face skin pixels
    win = fr[20:50, 18:46]; sk = (win[..., 3] > 128) & is_skin(win[..., :3]); skin = np.median(win[..., :3][sk], 0)
    skin_lab = oklab(skin[None])[0]
    hair = np.array([int(a.hair[i:i + 2], 16) for i in (1, 3, 5)])
    # per-cell recolour by REGION (the Hunyuan texture is realistic: stubble / shading specks on the cheeks, a beige cap shell):
    #   cap shell (light, unsaturated beige) -> removed (the engine models the cap); inner face + jaw + neck -> skin (+ the graft's
    #   blush tint); dark elsewhere -> near-black hair (lightness kept); other skin -> skin
    X, Y, Z = np.meshgrid((np.arange(nx) + i0 + 0.5) * H, (np.arange(ny) + j0 + 0.5) * H, (np.arange(nz) + k0 + 0.5) * H, indexing='ij')
    occ = Q > 0; C = np.zeros(Q.shape + (3,), int); C[occ] = pal[Q[occ] - 1]
    rb = C[..., 0] - C[..., 2]; Lm = lum(C.astype(np.uint8))
    cap = occ & (rb < 58) & (Lm > 110) & (Y > 84.0) & ~((X > 2.0) & (Y < 93.0))
    inner = ((Z / 8.4) ** 2 + ((Y - 84.5) / 8.6) ** 2 < 1) & (X > 1.0)
    from scipy import ndimage as ndi   # the jaw underside: the graft drops its dark shading below the chin -> a hole; close it with skin
    jaw = (Y < 81.0) & (X > -3.0) & (np.abs(Z) < 7.0)
    fill = ndi.binary_closing(occ, structure=np.ones((3, 3, 3)), iterations=3) & ~occ & jaw
    occ = occ | fill; Q = np.where(fill, 1, Q); C[fill] = skin.astype(int)
    low = (Y < 79.5) & (X > -3.0)
    dark = Lm < 95
    pink = np.clip((oklab(np.clip(C, 0, 255).astype(np.float64))[..., 1] - skin_lab[1]) * 4, 0, 1)
    newC = np.where(((inner | low) | ~dark)[..., None], skin[None, None, None] + (pink * 0.6)[..., None] * (np.array([238, 150, 140]) - skin)[None, None, None], hair[None, None, None] * (0.75 + 0.5 * np.clip(Lm, 0, 95) / 95)[..., None])
    Q[cap] = 0; occ = Q > 0
    # pinholes in the face surface (thin spots of the generated mesh): a column whose front voxel sits far behind its neighbours'
    # gets filled with skin up to their median depth
    hitp = occ; fiq = np.where(hitp.any(0), nx - 1 - np.argmax(hitp[::-1], 0), -1).astype(float); fiq[fiq < 0] = np.nan
    med = ndi.generic_filter(np.nan_to_num(fiq, nan=-1), lambda v: np.median(v[v >= 0]) if (v >= 0).sum() >= 5 else -1, size=5)
    xm = (med + i0 + 0.5) * H; nfill = 0
    for jj, kk in zip(*np.where((med >= 0) & ((np.nan_to_num(fiq, nan=-1) < med - 4)) & (xm > 2.0))):
        ytop = (jj + j0 + 0.5) * H
        if ytop > 95.0: continue
        hi = int(med[jj, kk]); lo = max(hi - 4, int(np.nan_to_num(fiq[jj, kk], nan=0)))
        sel = ~occ[lo:hi + 1, jj, kk]; occ[lo:hi + 1, jj, kk] = True; C[lo:hi + 1, jj, kk][sel] = skin.astype(int); newC[lo:hi + 1, jj, kk] = skin; nfill += 1
    print('pinholes filled', nfill)
    # specks: isolated hair-dark cells on skin (realistic stubble / shading) -> skin; isolated skin cells in the hair -> hair
    isH = occ & ~((inner | low) | ~dark); isS = occ & ~isH
    nH = ndi.convolve(isH.astype(np.int16), np.ones((3, 3, 3), np.int16), mode='constant'); nS = ndi.convolve(isS.astype(np.int16), np.ones((3, 3, 3), np.int16), mode='constant')
    toS = isH & (nH <= 7) & (nS >= 8); toH = isS & (nS <= 5) & (nH >= 10) & (Y > 84.0)
    newC[toS] = skin; newC[toH] = hair * 0.85; print('specks', int(toS.sum()), int(toH.sum()))
    pal2 = []; Qn = np.zeros_like(Q); key = {}
    for idx in zip(*np.where(occ)):
        c = tuple(int(v) // 3 * 3 for v in newC[idx]); q = key.get(c)
        if q is None: pal2.append(c); q = key[c] = len(pal2)
        Qn[idx] = q
    # the cap's underside band left at the back of the head (skin-toned after the recolour): gone (the engine's skull fill + cap cover it)
    Pc = np.array(pal2, float)
    isk = np.zeros(len(pal2) + 1, bool); isk[1:] = (Pc[:, 0] - Pc[:, 2] > 40) & (Pc.sum(1) > 330)
    Qn[isk[Qn] & (X < -2.5) & (Y > 86.5)] = 0
    # cute jaw: the generated (realistic) lower face is square; taper it toward the chin (|z| scaled down to 82% at the chin, front half)
    if a.taper > 0:
        f = 1 - a.taper * np.clip((86.0 - Y) / 9.0, 0, 1) ** 1.3 * np.clip((X + 4.0) / 5.0, 0, 1)
        ks = np.clip(np.round(((Z / f) / H) - k0 - 0.5).astype(int), 0, nz - 1); src = (Z / f) < (nz + k0) * H
        Qn = np.where(src & (np.abs(Z / f) < (nz / 2) * H), Qn[np.arange(nx)[:, None, None], np.arange(ny)[None, :, None], ks], 0)
    Q = Qn
    # features: r8e front pixels that are not plain skin, inside the face window, painted on the front-most voxel
    r0, r1 = map(int, a.rows.split(',')); hit = Q > 0; fi = np.where(hit.any(0), nx - 1 - np.argmax(hit[::-1], 0), -1); nf = 0
    for py in range(r0, r1):
        for px in range(32 - a.cols, 32 + a.cols + 1):
            c = fr[py, px]
            if c[3] < 128: continue
            if is_skin(c[None, :3])[0] and np.sqrt(((oklab(c[None, :3])[0] - skin_lab) ** 2).sum()) < 0.07: continue
            j = G['J1'] - (py - G['OY']) - j0; k = G['K1'] - (px - G['OX']) - k0
            if not (0 <= j < ny and 0 <= k < nz) or fi[j, k] < 0: continue
            i = fi[j, k]; x = (i + i0 + 0.5) * H
            if x < 2.0: continue
            col = tuple(int(v) for v in c[:3]); dd = [sum((p - q) ** 2 for p, q in zip(col, pq)) for pq in pal2]; q = int(np.argmin(dd))
            if dd[q] > 48: pal2.append(col); q = len(pal2) - 1
            Q[i, j, k] = q + 1; nf += 1
    used = sorted(set(np.unique(Q)) - {0}); remap = np.zeros(len(pal2) + 1, np.int32)
    for n, u in enumerate(used): remap[u] = n + 1
    Q = remap[Q]; P = np.array([pal2[u - 1] for u in used], np.uint8)
    hexes = ['#%02x%02x%02x' % tuple(p) for p in P]; hairIdx = [q for q, p in enumerate(P) if lum(p[None])[0] < 70]
    out = {**meta, 'tag': a.out, 'palette': hexes, 'hair': hairIdx, 'src': f'{a.shape} shape + {a.face} face', 'features': nf, 'rle': rle(Q)}
    (F / f'gen_{a.out}.js').write_text('// generated by tools/sprites/charlie_head8f.py (models r8f): Hunyuan anime-sheet head shape + the r8e face; RLE (value, run), value 0 = empty\nexport default ' + json.dumps(out) + ';\n')
    json.dump({k: v for k, v in out.items() if k != 'rle'}, open(W / f'graft_{a.out}.json', 'w'), indent=1)
    np.savez_compressed(W / f'graft_{a.out}.npz', Q=Q.astype(np.uint8), pal=P, i0=i0, j0=j0, k0=k0)
    # states: the face tag's states with every material carried as an explicit colour
    st = json.loads((F / f'genstates_{a.face}.js').read_text().split('export default ', 1)[1].rstrip().rstrip(';'))
    fd = json.loads((F / f'gen_{a.face}.js').read_text().split('export default ', 1)[1].rstrip().rstrip(';'))
    src = {f'g{a.face}_{i}': c for i, c in enumerate(fd['palette'])}; src.update(st['extraPalette'])
    names = {}; extra = {}
    def nm(m):
        h = src[m]
        if h not in names: names[h] = f'g{a.out}_s{len(names)}'; extra[names[h]] = h
        return names[h]
    for L in st['layers'].values():
        for cells in L.values():
            for c in cells: c[2] = nm(c[2])
    st.update(tag=a.out, src=f"{st.get('src')} (r8f carry)", extraPalette=extra)
    (F / f'genstates_{a.out}.js').write_text('// generated by tools/sprites/charlie_head8f.py (models r8f): the r8e face states, colours carried\nexport default ' + json.dumps(st) + ';\n')
    # quick projections
    def proj(axis):
        A = np.moveaxis(Q, axis, -1); h = A > 0; dd = np.where(h.any(-1), A.shape[-1] - 1 - np.argmax(h[..., ::-1], -1), -1)
        img = np.full(dd.shape + (3,), 60, np.uint8); m = dd >= 0; img[m] = P[np.take_along_axis(A, np.maximum(dd, 0)[..., None], -1)[..., 0][m] - 1]; return img
    f = Image.fromarray(np.ascontiguousarray(proj(0)[::-1, ::-1])); s = Image.fromarray(np.ascontiguousarray(proj(2).transpose(1, 0, 2)[::-1]))
    f = f.resize((f.width * 8, f.height * 8), Image.NEAREST); s = s.resize((s.width * 8, s.height * 8), Image.NEAREST)
    o = Image.new('RGB', (f.width + s.width + 20, max(f.height, s.height)), (40, 40, 48)); o.paste(f, (0, 0)); o.paste(s, (f.width + 20, 0)); o.save(W / f'graft_{a.out}.png')
    print(json.dumps({'tag': a.out, 'features': nf, 'colours': len(hexes), 'states_colours': len(extra)}))


if __name__ == '__main__':
    main()
