import sys; sys.argv_ = sys.argv; sys.argv = ['x']
exec(open('/home/jade/Documents/vibesong/work/max_r1/hair2/r4/cpu4.py').read().split('VW = {')[0]); sys.argv = sys.argv_
v = sys.argv[1]; a, As, Ah, Af = ref(v); m0 = idmap(sys.argv[2], v) > 0; m1 = idmap(sys.argv[3], v) > 0
add = m1 & ~m0; rem = m0 & ~m1; print('added', add[:700].sum(), 'of which outside drawing', (add & ~As)[:700].sum(), 'removed', rem[:700].sum())
ys, xs = np.nonzero(add[:700]); print('added bbox', xs.min() if len(xs) else None, xs.max() if len(xs) else None, ys.min() if len(ys) else None, ys.max() if len(ys) else None)
o = (a * 0.5 + 64).astype(np.uint8); o[add] = (255, 0, 0); o[rem] = (0, 255, 0); cv2.imwrite(sys.argv[4], o[0:760, 130:890])
