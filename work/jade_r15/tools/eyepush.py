# eyepush.py TAG : r2 eyeball placement. Moves both eye centres in build/TAG_fit.npz by EYEDZ metres along z (negative = into the head) and scales them by EYES_ (env).
# In the ortho front view a z move does not change the projected iris; it tucks the eyeball behind the lid corners so the 3/4 views stop showing sclera past the outer corner.
import sys, os, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; fp = f'{W}/build/{TAG}_fit.npz'; st = dict(np.load(fp))
dz = float(os.environ.get('EYEDZ', '-0.0015')); dx = float(os.environ.get('EYEDX', '0')); s = float(os.environ.get('EYES_', '1'))
ec = st['ec'].copy(); ec[:, 2] += dz; ec[0, 2] += float(os.environ.get('EYEDZ0', '0')); ec[1, 2] += float(os.environ.get('EYEDZ1', '0'));   # r20 Jade: per-eye z (eye 1 = character's right sat 2.3 mm further forward than eye 0)
ec[:, 0] += dx * np.sign(ec[:, 0]); st['ec'] = ec.astype(st['ec'].dtype); st['es'] = (st['es'] * s).astype(st['es'].dtype); np.savez(fp, **st)
print('EYEPUSH', TAG, 'dz', dz, 'dx', dx, 'scale', s, 'ec', ec.round(4).tolist())
