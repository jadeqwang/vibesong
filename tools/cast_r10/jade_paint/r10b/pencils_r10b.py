#!/usr/bin/env python3
"""r10b Jade: move the r9b pencil X from the bun centre down/forward to the bun-head junction (prop voxels only).

pencils_r10b.py <in r10 rawgrid npz> <out npz> [--bun x y z (390-grid)] [--check]
1. Rebuild the pre-pencil hair state in the pencil box exactly as jadefix_r9b did (its removal pass on the r9 canon npz),
   and paste that box over the input: the old r9b pencils are gone, bun/head voxels are the r9 ones.
2. Build the same procedural pencils (same size, 50 deg X, lean, colours, pink her right -x / blue her left +x, caps up)
   with the crossing at --bun. Tip-side half (below the crossing) is only painted into voxels that already exist
   (no new geometry poking out of head/bun); exposed tip voxels take the local hair colour (as r9b).
The pencil box (390: x 28-112, y 352-400, z -2..46) is behind the face (face front z ~69+), so face paint is untouched.
"""
import sys, json, inspect, argparse
import numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/tools/sprites')
import jadefix_r9b as J

R9CANON = '/home/jade/Documents/vibesong/engine/out/review/chars3d_r7/r9/jade/work/vox_jp_mv4j_s7_520_canon.npz'
OLD_BUN = [69, 371, 22]

src = inspect.getsource(J.fix_pencils)
assert 'bun = W([69, 371, 22])' in src and '    # ---- new pencils' in src and 'o[ins] = True;' in src
src = src.replace('def fix_pencils(G, dbg):', 'def fix_pencils_v(G, dbg, BUN, NOPEN=False, TIPS_INSIDE=False, EXT=None):')
src = src.replace('ymax_i, ext_lo, ext_hi = idx[:, 1].max(), idx.min(0), idx.max(0)',
                  'ymax_i, ext_lo, ext_hi = idx[:, 1].max(), idx.min(0), idx.max(0)\n    if EXT is not None:\n        ymax_i, ext_lo, ext_hi = EXT')
assert 'if EXT is not None' in src
src = src.replace('    # ---- new pencils', '    if NOPEN:\n        return\n    # ---- new pencils')
src = src.replace('bun = W([69, 371, 22])', 'bun = W(BUN)')
# tip-side voxels only where geometry already exists
src = src.replace('        o = G.occ[bsl]; cc = G.rgb[bsl]\n',
                  '        o = G.occ[bsl]; cc = G.rgb[bsl]\n'
                  '        if TIPS_INSIDE:\n            ins &= ~((t < (1 - f) * L) & ~o)\n')
assert 'if TIPS_INSIDE' in src
exec(src, J.__dict__)
fix_pencils_v = J.fix_pencils_v

ap = argparse.ArgumentParser()
ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--bun', type=float, nargs=3, default=OLD_BUN)
ap.add_argument('--check', action='store_true')
a = ap.parse_args()

G = J.Grid(a.inp)
sl = G.box(J.W([28, 352, -2]), J.W([112, 400, 46]))
rep = dict(bun_390=a.bun, bun_idx=G.fidx(J.W(a.bun)).round(1).tolist(), box=[[s.start, s.stop] for s in sl])

if a.check:   # the original full r9b pass on the r9 canon must reproduce the input inside the pencil box
    C = J.Grid(R9CANON); d = {}
    fix_pencils_v(C, d, OLD_BUN)
    rep['check_occ_diff'] = int((C.occ[sl] != G.occ[sl]).sum())
    rep['check_rgb_diff'] = int(((C.rgb[sl] != G.rgb[sl]).any(-1) & G.occ[sl]).sum())

_i = np.argwhere(G.occ)   # extents of the input figure (incl. its pencils): new pencils stay inside, same top row
EXT = (_i[:, 1].max(), _i.min(0), _i.max(0))
R = J.Grid(R9CANON); d = {}
fix_pencils_v(R, d, OLD_BUN, NOPEN=True)
G.occ[sl] = R.occ[sl]; G.rgb[sl] = R.rgb[sl]
dbg = {}
fix_pencils_v(G, dbg, a.bun, TIPS_INSIDE=True, EXT=EXT)
rep['pencils'] = dbg.get('pencils'); rep['tip_hidden'] = dbg.get('pencil_tip_voxels_hidden')
z = np.load(a.inp)
ch = (G.occ != z['occ']) | ((G.rgb != z['rgb']).any(-1) & G.occ)
idx = np.argwhere(ch)
rep['changed'] = int(len(idx)); rep['changed_lo'] = idx.min(0).tolist(); rep['changed_hi'] = idx.max(0).tolist()
np.savez_compressed(a.out, occ=G.occ, rgb=G.rgb, **G.extra)
print(json.dumps(rep, default=float))
