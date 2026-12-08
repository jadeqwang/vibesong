"""Head bit-identity after a body swap (xcc). xcc_rigbody keeps the Neck/Head GLOBAL rest, so the Neck LOCAL translation is
recomputed under the moved Spine2; Godot composes the chain in float32, so the Neck/Head global can land 1 ulp off the pin's ->
sub-pixel hair moves -> alpha-to-coverage speckle (~900 hair px change; b13 + xcc_mb*). This emulates Godot's float32 FK
(Basis from quaternion, Transform3D product) and searches the float32 neighbours of the Neck translation until the new Neck global
origin equals the pin's bit for bit (basis is unchanged: rotations untouched).  usage: neckexact.py PIN.glb IN.glb OUT.glb"""
import sys, itertools, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/male'); from xcc_glb import GLB
f = np.float32
def basis_q(q):
    x, y, z, w = [f(v) for v in q]; d = x*x+y*y+z*z+w*w; s = f(2.0)/d
    xs, ys, zs = x*s, y*s, z*s; wx, wy, wz = w*xs, w*ys, w*zs; xx, xy, xz = x*xs, x*ys, x*zs; yy, yz, zz = y*ys, y*zs, z*zs
    return np.array([[f(1)-(yy+zz), xy-wz, xz+wy], [xy+wz, f(1)-(xx+zz), yz-wx], [xz-wy, yz+wx, f(1)-(xx+yy)]], dtype=f)
def dot(a, b): return (a[0]*b[0]+a[1]*b[1])+a[2]*b[2]
def mul(P, C):   # Transform3D P * C (float32, Godot order)
    PB, PO = P; CB, CO = C
    O = np.array([dot(PB[0], CO), dot(PB[1], CO), dot(PB[2], CO)], dtype=f)+PO
    B = np.array([[dot(np.array([CB[0][j], CB[1][j], CB[2][j]], dtype=f), PB[i]) for j in range(3)] for i in range(3)], dtype=f)
    return B, O.astype(f)
def local(n):
    B = basis_q(n.get('rotation', [0, 0, 0, 1])); s = np.array(n.get('scale', [1, 1, 1]), dtype=f); B = (B*s[None, :]).astype(f)
    return B, np.array(n.get('translation', [0, 0, 0]), dtype=f)
def glob(J, i, par, memo):
    if i in memo: return memo[i]
    L = local(J['nodes'][i]); memo[i] = mul(glob(J, par[i], par, memo), L) if i in par else L; return memo[i]
pin, g = GLB(sys.argv[1]).J, GLB(sys.argv[2])
J = g.J; par = {c: i for i, n in enumerate(J['nodes']) for c in n.get('children', [])}; parp = {c: i for i, n in enumerate(pin['nodes']) for c in n.get('children', [])}
name = {n['name']: i for i, n in enumerate(J['nodes'])}; namep = {n['name']: i for i, n in enumerate(pin['nodes'])}
for nm in ('Neck',):
    i, ip = name[nm], namep[nm]
    tgtB, tgtO = glob(pin, ip, parp, {}); PB, PO = glob(J, par[i], par, {})
    t0 = np.array(J['nodes'][i]['translation'], dtype=f); best = None
    steps = range(-6, 7)
    for d in itertools.product(steps, steps, steps):
        t = t0.copy()
        for k in range(3):
            for _ in range(abs(d[k])): t[k] = np.nextafter(t[k], f(np.inf) if d[k] > 0 else f(-np.inf))
        B, O = mul((PB, PO), (local(J['nodes'][i])[0], t))
        e = int(np.sum(O != tgtO)); dist = sum(abs(x) for x in d)
        if best is None or (e, dist) < best[:2]: best = (e, dist, t.copy(), B)
        if e == 0 and dist == 0: break
    e, dist, t, B = best
    print('NECKEXACT', nm, 'components off', e, 'ulp steps', dist, 'basis same', bool(np.array_equal(B, tgtB)), 'origin', tgtO.tolist())
    J['nodes'][i]['translation'] = [float(x) for x in t]
    assert e == 0, 'no exact float32 Neck translation found'
g.save(sys.argv[3])
# self-check: emulated Head global equals the pin's
h, hp = name['Head'], namep['Head']; a = glob(J, h, par, {}); b = glob(pin, hp, parp, {})
print('HEAD global bit-identical (emulated):', bool(np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])))
