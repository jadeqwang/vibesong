#!/usr/bin/env python3
"""r9c exp2 expression probe: cut the face region out of an expression voxel model as a swappable patch and paste it onto
the base model (same geometry source, same density). Works on the RAW voxel npz (rawvox_r9.py vox output) and re-cleans
the composite with rawvox_r9.clean_r9 so both share one palette.

  exprpatch_r9c.py <base_raw.npz> <expr_raw.npz> <out_prefix> --ell cx,cy,rx,ry [--eyes 0.875,0.925] [--feather 0.004]
World ellipse (x, y) on the front half of the head (z > head centre z). Writes <out_prefix>_patch.npz (voxel indices +
colours), <out_prefix>_raw.npz, <out_prefix>_clean.npz, <out_prefix>_seam.json (occupancy diff + border colour step).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rawvox_r9 as RV  # noqa: E402
import mesh2vox as M  # noqa: E402


def load(p):
    z = np.load(p); return {k: z[k] for k in z.files}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('base'); ap.add_argument('expr'); ap.add_argument('out')
    ap.add_argument('--ell', required=True); ap.add_argument('--eyes', default='0.875,0.925'); ap.add_argument('--feather', type=float, default=0.004)
    ap.add_argument('--tone', type=int, default=1)
    a = ap.parse_args()
    B, E = load(a.base), load(a.expr)
    cx, cy, rx, ry = map(float, a.ell.split(','))
    s = float(B['voxel_size']); o = B['origin']
    so = E['origin']; ss = float(E['voxel_size'])
    assert abs(ss - s) < 1e-6 * max(1, s) * 100, (ss, s)
    sh = np.round((so - o) / s).astype(int)          # expr grid offset in base voxel units
    ob, oe = B['occ'], E['occ']
    # expr occupancy/colour resampled into the base grid
    Eocc = np.zeros_like(ob); Ergb = np.zeros_like(B['rgb'])
    sl_b = tuple(slice(max(0, sh[i]), min(ob.shape[i], sh[i] + oe.shape[i])) for i in range(3))
    sl_e = tuple(slice(sl_b[i].start - sh[i], sl_b[i].stop - sh[i]) for i in range(3))
    Eocc[sl_b] = oe[sl_e]; Ergb[sl_b] = E['rgb'][sl_e]
    ix, iy, iz = np.indices(ob.shape)
    X = o[0] + (ix + 0.5) * s; Y = o[1] + (iy + 0.5) * s; Z = o[2] + (iz + 0.5) * s
    hz = float(B['head'][1])
    r = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)
    w = np.clip((1 - r) * min(rx, ry) / a.feather, 0, 1) * (Z > hz)
    region = (w > 0) & ob
    occ_diff = int(((ob ^ Eocc) & (w > 0)).sum())
    both = region & Eocc
    rgb = B['rgb'].astype(np.float64)
    # tone match: per-channel gain so the expr skin matches the base skin in the feather band (generators drift in tone)
    band = both & (w < 1) & (B['rgb'].mean(-1) > 90)
    gain = np.ones(3)
    if a.tone and band.sum() > 20:
        gain = np.clip(np.median(B['rgb'][band].astype(np.float64), 0) / np.maximum(np.median(Ergb[band].astype(np.float64), 0), 1), 0.7, 1.4)
        Ergb = np.clip(Ergb.astype(np.float64) * gain, 0, 255)
    rgb[both] = (1 - w[both, None]) * rgb[both] + w[both, None] * Ergb[both]
    # seam metric: colour step across the patch border ring on the surface (composite vs base's own step there)
    surf = ob & ~ndi.binary_erosion(ob)
    inner = surf & (w > 0) & (w < 1); outer = surf & (r >= 1) & (r < 1 + 2.5 * s / min(rx, ry)) & (Z > hz)
    def lab(c): return M.srgb2oklab(c.astype(np.float64))
    def step(cols):
        return float(np.linalg.norm(lab(cols[inner]).mean(0) - lab(cols[outer]).mean(0)))
    seam = dict(tone_gain=[round(float(g), 3) for g in gain], occupancy_mismatch_in_patch=occ_diff, patch_voxels=int(region.sum()), patch_surface=int((region & surf).sum()),
                border_step_composite=step(rgb), border_step_base=step(B['rgb'].astype(np.float64)),
                border_step_expr_raw=step(np.where(Eocc[..., None], Ergb, B['rgb']).astype(np.float64)),
                mean_dE_ring_base_vs_expr=float(np.linalg.norm(lab(B['rgb'][outer]) - lab(Ergb[outer]), axis=1)[Eocc[outer]].mean()))
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    pidx = np.argwhere(both)
    np.savez_compressed(f'{out}_patch.npz', idx=pidx.astype(np.int16), rgb=np.clip(rgb[both], 0, 255).astype(np.uint8),
                        weight=w[both].astype(np.float16), voxel_size=s, origin=o, ellipse=np.array([cx, cy, rx, ry]))
    V = dict(occ=ob, rgb=np.clip(rgb, 0, 255).astype(np.uint8), size=s, origin=o)
    np.savez_compressed(f'{out}_raw.npz', occ=ob, rgb=V['rgb'], voxel_size=s, origin=o, height=B['height'], head=B['head'])
    Vc, pal = RV.clean_r9(V, 44, [float(x) for x in a.eyes.split(',')], float(B['height']))
    np.savez_compressed(f'{out}_clean.npz', occ=Vc['occ'], rgb=Vc['rgb'], voxel_size=s, origin=o, palette=pal, height=B['height'], head=B['head'])
    json.dump(seam, open(f'{out}_seam.json', 'w'), indent=1)
    print(json.dumps(seam))


if __name__ == '__main__':
    main()
