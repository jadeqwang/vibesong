import sys
# r22/score_audit.py : 39/39 primary cells + LPIPS per row, r22base (r21x1 on live godot) vs r22a (patched copy); logic = tmp/astra_w7/score_audit.py
import json, importlib.util
spec = importlib.util.spec_from_file_location('max_publish', 'page/publish.py'); pub = importlib.util.module_from_spec(spec); spec.loader.exec_module(pub)
tot = [0, 0]; diff = []
for sf, views in [('', [(v, pr) for v, _, pr in pub.VIEWS] + [('head_front_blink', False)]), ('_expr', [(v, False) for v, _ in pub.EXPRS])]:
    docs = [json.load(open(f'metric/out/{t}/scores{sf}.json')) for t in (sys.argv[1], sys.argv[2])]
    for k, pr in views:
        flags = [[pub.passes(m, pub.get(s[k], m), pub.thr(m, k, pr)) for m in pub.BAR] for s in docs]
        n = [sum(bool(v) for v in ff) for ff in flags]; valid = sum(v is not None for v in flags[1])
        if pr: tot = [a + b for a, b in zip(tot, n)]
        a, b = [s[k]['lpips'] for s in docs]; diff.append(b - a)
        print(f'{k}{sf:6s} {a:.5f} {b:.5f} {b-a:+.5f} {n[0]}/{valid} -> {n[1]}/{valid}')
print('primary', tot, 'max lpips rise', max(diff))
