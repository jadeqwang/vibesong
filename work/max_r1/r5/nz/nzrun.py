# nzrun.py SCRIPT args : r5 nz (nose) branch runner. Runs a tool with fitlib.new_uvs patched by the NOSE5UV frozen alar island file (= the gated block to merge into
# fitlib.new_uvs, see the end of this file). NOSE5UV unset: no patch, bit-identical to '.venv/bin/python SCRIPT args'.
import sys, os, runpy
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
import numpy as np, fitlib
if os.environ.get('NOSE5UV'):
    _orig = fitlib.new_uvs
    def new_uvs(D):
        buv, euv, cls = _orig(D); tri = D['Body']['tri']
        if os.path.exists(os.environ['NOSE5UV']):   # MERGE: in fitlib.new_uvs, after the JAWUV block:
            _az = np.load(os.environ['NOSE5UV']); uv = buv.reshape(len(tri), 3, 2).copy(); uv[_az['alar']] = _az['uv']; buv = uv.reshape(-1, 2).astype(np.float32)
        if os.environ.get('NOSE5INNER') and os.path.exists(os.environ['NOSE5INNER']):   # MERGE: same place: nostril-pocket (MH_Inner) tris that show through the sill / upper-lip fold in neutral views sample the body skin swatch, not the dark inner one
            b = D['Body']; m = np.zeros(len(tri), bool); m[np.load(os.environ['NOSE5INNER'])['tris']] = True; m = fitlib.quad_expand(b, m) & (b['tri_mat'] == list(b['mats']).index('MH_Inner'))
            uv = buv.reshape(len(tri), 3, 2).copy(); uv[m] = fitlib.SW['body']; buv = uv.reshape(-1, 2).astype(np.float32)
        return buv, euv, cls
    fitlib.new_uvs = new_uvs
sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')
