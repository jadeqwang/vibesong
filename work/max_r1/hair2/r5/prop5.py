# r5/prop5.py TAG [TAG..] : PROPORTION probe along the profile arc. scalp radius rs(th) from the body mesh alone; hair thickness t = r(th) - rs(th) for drawing and render.
# 'proportional target' = drawing thickness scaled by k = render/drawing thickness over th 80-100 (the crown height the front views allow); prints render - target (mm)
import sys; _ARGS = list(sys.argv); sys.argv = ["x"]
exec(open('/home/jade/Documents/vibesong/work/max_r1/hair2/r5/arc5.py').read().split("VV = ['head_profile_l'")[0]); sys.argv = _ARGS
def bodymask(v):
    Vs = [b[0] for b in BODY]; Ts = []; n = 0
    for V, t in BODY: Ts.append(t + n); n += len(V)
    Vv = np.concatenate(Vs); Tt = np.ascontiguousarray(np.concatenate(Ts), np.int32); res = 1024
    p = np.ascontiguousarray(proj(cam(v), Vv, res), np.float32); dep = np.zeros(res * res, np.float32); ids = np.zeros(res * res, np.int32); ba = np.zeros(2 * res * res, np.float32)
    _r(res, res, len(Tt), *[ctypes.c_void_p(q.ctypes.data) for q in (p, Tt, dep, ids, ba)]); return ids.reshape(res, res) >= 0
ANG2 = np.arange(30, 211, 10)
for v in ['head_profile_l', 'head_profile_r']:
    a, As, Ah, Af = ref(v); rsc, _ = polar(bodymask(v), v, ANG2); rd, _ = polar(As, v, ANG2); td = rd - rsc
    print(f'== {v[5:]}   th: ' + ' '.join(f'{x:4d}' for x in ANG2)); print('  scalp r     ' + ' '.join(f'{x:4.0f}' for x in rsc)); print('  drw thick   ' + ' '.join(f'{x:4.0f}' for x in td))
    sel = (ANG2 >= 80) & (ANG2 <= 100)
    for T in sys.argv[1:]:
        rr, _ = polar(idmap(T, v) > 0, v, ANG2); tr = rr - rsc; k = tr[sel].mean() / td[sel].mean()
        print(f'  {T:6s} thick ' + ' '.join(f'{x:4.0f}' for x in tr) + f'   k={k:.2f}'); print(f'  {T:6s} -tgt  ' + ' '.join(f'{x:+4.0f}' for x in tr - k * td))
