# Geometry parity: native GDScript build dump (tools/build_world.gd --dump) vs the engine export (the ORACLE,
# bakeoff/godot_look/world/manifest.json + bin/). Oracle meshes are triangle-culled to the shot, so every ORACLE vertex
# is matched to its nearest native vertex (world space) and position / normal / colour differences are reported;
# instanced objects are compared instance by instance (oracle keep list). usage:
#   .venv/bin/python tools/geodiff.py out/geo/<dump> [--world ../godot_look/world] [--json out.json]
import json, sys, numpy as np
from scipy.spatial import cKDTree
args = sys.argv[1:]; dump = args[0]
W = args[args.index('--world') + 1] if '--world' in args else '../godot_look/world'
man = json.load(open(W + '/manifest.json'))
D = json.load(open(dump + '.json')); B = np.fromfile(dump + '.bin', dtype=np.uint8)
def sec(o, k, dt=np.float32, n=None):
    if k not in o['sec']: return None
    a, b = o['sec'][k]; r = np.frombuffer(B[a:a + b].tobytes(), dtype=dt)
    return r.reshape(-1, n) if n else r
def mat4(e): return np.array(e, dtype=np.float64).reshape(4, 4).T   # column-major list -> 4x4
def xform(M, P): return P @ M[:3, :3].T + M[:3, 3]
def oracle_attr(o, b, name, n):
    if name not in o['attrs']: return None
    a = o['attrs'][name]; cnt = o['nv']; return np.frombuffer(b[a['off']:a['off'] + 4 * a['n'] * cnt].tobytes(), dtype=np.float32).reshape(cnt, a['n'])[:, :n]
rows = []; ok_all = True
for o in D['objs']:
    k = int(o.get('oracle', -1)); r = {'id': o['id'], 'oracle': k}
    if k < 0: rows.append(r); continue
    O = man['objs'][k]; ob = np.fromfile(W + '/' + O['bin'], dtype=np.uint8)
    MN = mat4(o['matrix']); MO = mat4(O['matrix'])
    r['matrix_maxdiff'] = float(np.abs(MN - MO).max())
    pos = sec(o, 'pos', n=3); nrm = sec(o, 'nrm', n=3); col = sec(o, 'col', n=3); idx = sec(o, 'idx', np.int32)
    ntri = (len(idx) if o['indexed'] else len(pos)) // 3
    r.update(ntri=ntri, ntri0_oracle=O['ntri0'], ntri_kept=O['ntri'], nv=len(pos))
    opos = oracle_attr(O, ob, 'position', 3)
    if o['kind'] == 'inst':
        r['base_pos_maxdiff'] = float(np.abs(np.sort(opos, 0) - np.sort(pos[:len(opos)], 0)).max()) if len(opos) == len(pos) else 'nv differs %d/%d' % (len(opos), len(pos))
        xf = sec(o, 'inst_xf', n=16); ic = sec(o, 'inst_col', n=3); inst = O.get('inst') or {}
        n = inst.get('n', 0); total = inst.get('total', n); keep = inst.get('keep') or list(range(n))
        r.update(ninst=len(xf), ninst_oracle_total=total, ninst_kept=n)
        if n and len(xf) == total:
            OM = np.frombuffer(ob[inst['off']:inst['off'] + 64 * n].tobytes(), dtype=np.float32).reshape(n, 16)
            r['inst_xf_maxdiff'] = float(np.abs(OM - xf[keep]).max())
            if inst.get('colOff') is not None:
                OC = np.frombuffer(ob[inst['colOff']:inst['colOff'] + 12 * n].tobytes(), dtype=np.float32).reshape(n, 3)
                r['inst_col_maxdiff'] = float(np.abs(OC - ic[keep]).max())
        ok = r.get('inst_xf_maxdiff', 1) < 1e-3 and r.get('inst_col_maxdiff', 0) < 2e-3 and total == len(xf)
    else:
        WP = xform(MN, pos.astype(np.float64)); WO = xform(MO, opos.astype(np.float64))
        tree = cKDTree(WP); d, j = tree.query(WO)
        r['pos_maxdiff'] = float(d.max()); r['pos_meandiff'] = float(d.mean())
        onrm = oracle_attr(O, ob, 'normal', 3); ocol = oracle_attr(O, ob, 'color', 3)
        hasn = onrm is not None and nrm is not None and len(nrm); hasc = ocol is not None and col is not None and len(col)
        dn = np.abs(onrm - nrm[j]).max(1) if hasn else np.zeros(len(WO)); dc = np.abs(ocol - col[j]).max(1) if hasc else np.zeros(len(WO))
        # coincident vertices (voxel / flat-shaded seams carry different normals + AO colours at one position): best candidate
        bad = (dn > 1e-3) | (dc > 2e-3)
        for t in np.nonzero(bad)[0]:
            cand = tree.query_ball_point(WO[t], 1e-4)
            if not cand: continue
            sc = [((np.abs(onrm[t] - nrm[c]).max() if hasn else 0.0), (np.abs(ocol[t] - col[c]).max() if hasc else 0.0)) for c in cand]
            bn, bc = min(sc, key=lambda q: (q[0] > 1e-3, q[1]))
            dn[t] = bn; dc[t] = bc
        if hasn: r['nrm_maxdiff'] = float(dn.max()); r['nrm_bad_frac'] = float((dn > 1e-3).mean())
        if hasc: r['col_maxdiff'] = float(dc.max()); r['col_bad_frac'] = float((dc > 2e-3).mean())
        ok = r['pos_maxdiff'] < 1e-3 and r.get('nrm_maxdiff', 0) < 2e-3 and r.get('col_maxdiff', 0) < 2e-3 and ntri == O['ntri0']
    r['ok'] = bool(ok and r['matrix_maxdiff'] < 1e-6); ok_all &= r['ok']; rows.append(r)
for r in rows: print(json.dumps(r))
print('ALL OK' if ok_all else 'DIFFERENCES FOUND')
if '--json' in args: json.dump(rows, open(args[args.index('--json') + 1], 'w'), indent=1)
