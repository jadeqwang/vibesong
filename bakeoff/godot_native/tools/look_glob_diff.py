# per-key max abs error of out/look_glob_test.json vs the oracle tracks.json glob + lights. python3 tools/look_glob_diff.py [glob|glob_derived]
import json, sys
which = sys.argv[1] if len(sys.argv) > 1 else 'glob'
tr = json.load(open('../godot_look/world/tracks.json')); me = json.load(open('out/look_glob_test.json'))
err = {}; worst = {}
def walk(a, b, path, k):
    if isinstance(a, dict):
        for kk in a:
            if kk not in b: err.setdefault(path + '.' + kk, 'MISSING'); continue
            walk(a[kk], b[kk], path + '.' + kk, k)
    elif isinstance(a, list):
        if not isinstance(b, list) or len(a) != len(b): err[path] = 'SHAPE'; return
        if a and isinstance(a[0], list):
            for i, (x, y) in enumerate(zip(a, b)): walk(x, y, path, k)
        else:
            for x, y in zip(a, b): walk(x, y, path, k)
    elif a is None or b is None:
        if a != b: err[path] = 'NULL'
    else:
        e = abs(float(a) - float(b))
        if not isinstance(err.get(path, 0.0), str) and e >= err.get(path, 0.0): err[path] = e; worst[path] = (k, a, b)
for k in range(len(tr['t'])):
    o = dict(tr['glob'][k]); o['lights'] = {u: dict(L['l'][k], m=L['m'][k]) for u, L in tr['lights'].items()}
    walk(o, me[which][k], '', k)
for p, e in sorted(err.items()):
    w = worst.get(p)
    print(f"{p:28s} {e if isinstance(e, str) else f'{e:.3g}':>10s}" + (f"   @k{w[0]} t={tr['t'][w[0]]:.4f} oracle {w[1]} mine {w[2]}" if w and not isinstance(e, str) and e > 1e-5 else ''))
