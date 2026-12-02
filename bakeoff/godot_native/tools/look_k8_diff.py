# (k8) per-key max abs error of out/look_k8_test.json (builders/act3/look_k8.gd) vs the drop oracle tracks.json glob (+ k8 / fin8) + lights.
#   python3 tools/look_k8_diff.py [--all]      (--all: list every key, else only keys with error > 1e-5 plus a summary)
import json, sys
tr = json.load(open('../drop_oracle/world/tracks.json')); me = json.load(open('out/look_k8_test.json'))
SKIP = {'k8.cam', 'k8.look.uInvProj', 'k8.look.uCamWorld', 'k8.look.uShadowM', 'k8.dof.uFocus', 'k8.dof.uAperture'}   # inputs / per-pass matrices / the previous sub-frame's DOF uniforms
err = {}; worst = {}
def walk(a, b, path, k):
    if path.lstrip('.') in SKIP: return
    if isinstance(a, dict):
        for kk in a:
            if (path + '.' + kk).lstrip('.') in SKIP: continue
            if kk not in b: err.setdefault(path + '.' + kk, 'MISSING'); continue
            walk(a[kk], b[kk], path + '.' + kk, k)
    elif isinstance(a, list):
        if not isinstance(b, list) or len(a) != len(b): err[path] = 'SHAPE'; return
        for x, y in zip(a, b): walk(x, y, path, k)
    elif a is None or b is None:
        if a != b: err[path] = 'NULL'
    elif isinstance(a, str) or isinstance(b, str):
        if a != b: err[path] = f'STR {a!r} vs {b!r}'
    else:
        e = abs(float(a) - float(b))
        if not isinstance(err.get(path, 0.0), str) and e >= err.get(path, 0.0): err[path] = e; worst[path] = (k, a, b)
for k in range(len(me['t'])):
    o = dict(tr['glob'][k]); o['lights'] = {u: dict(L['l'][k], m=L['m'][k]) for u, L in tr['lights'].items()}
    walk(o, me['glob'][k], '', k)
allk = '--all' in sys.argv; nbad = 0
for p, e in sorted(err.items()):
    w = worst.get(p); bad = isinstance(e, str) or e > 1e-5; nbad += bad
    if allk or bad: print(f"{p.lstrip('.'):34s} {e if isinstance(e, str) else f'{e:.3g}':>10s}" + (f"   @k{w[0]} t={tr['t'][w[0]]:.4f} oracle {w[1]} mine {w[2]}" if w and not isinstance(e, str) and e > 1e-5 else ''))
num = [e for e in err.values() if not isinstance(e, str)]
print(f'{len(me["t"])} frames, {len(err)} keys compared, {nbad} keys > 1e-5, max numeric err {max(num):.3g}')
