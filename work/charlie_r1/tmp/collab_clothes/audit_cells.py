"""Primary bar cells (work/charlie_r1/page/publish.py BAR/thr/passes) for metric/out/TAG/scores*.json; optional REF tag to diff.
usage: audit_cells.py TAG [REFTAG]"""
import sys, json, importlib.util
R = '/home/jade/Documents/vibesong/work/charlie_r1/'
spec = importlib.util.spec_from_file_location('pub', R+'page/publish.py'); pub = importlib.util.module_from_spec(spec); spec.loader.exec_module(pub)
def load(t):
    S = {}
    for f in ('scores.json', 'scores_expr.json'):
        try: S.update(json.load(open(f'{R}metric/out/{t}/{f}')))
        except FileNotFoundError: pass
    return S
def cells(S):
    out = {}
    for v, _, primary in pub.VIEWS:
        if not primary or v not in S: continue
        for k in pub.BAR:
            t = pub.thr(k, v, primary)
            if t is None: continue
            val = pub.get(S[v], k); out[(v, k)] = (val, t, bool(pub.passes(k, val, t)))
    return out
A = cells(load(sys.argv[1])); B = cells(load(sys.argv[2])) if len(sys.argv) > 2 else {}
print('CELLS %s %d/%d' % (sys.argv[1], sum(c[2] for c in A.values()), len(A)), ('| %s %d/%d' % (sys.argv[2], sum(c[2] for c in B.values()), len(B))) if B else '')
for key, (val, t, p) in A.items():
    b = B.get(key)
    if not p or (b and not b[2]): print('  FAIL' if not p else '  ref-fail', key, val, 'thr', t, '| ref', b[0] if b else None)
