"""r4_keys.py DUMP_DIR JAW.npz BASIS_DELTA.npy OUT.npz: final Head shape keys = re-hinged jaw keys (r4_jaw.py) + the basis fix
(r4_mouthfix.py: closed lips, nostril folds) added to EVERY key incl. Basis; Teeth.L / Tongue keys from JAW.npz unchanged."""
import sys, os, numpy as np
D, JW, DL, OUT = sys.argv[1:5]
h = dict(np.load(os.path.join(D, 'dump_Head.npz'))); J = dict(np.load(JW)); d = np.load(DL); out = {}
for k in h:
    if k.startswith('sk_'):
        n = k[3:]; out[f'Head|{n}'] = J.get(f'Head|{n}', h[k]) + d
for k, v in J.items():
    if not k.startswith('Head|'): out[k] = v
# teeth a little further back (white teeth read through the closed lip seam in toon shading); every key incl. Basis
TB = float(os.environ.get('TEETH_BACK', '0.001'))
for tn in ('Teeth.U', 'Teeth.L'):
    p = os.path.join(D, f'dump_{tn}.npz')
    if not os.path.exists(p): continue
    t = dict(np.load(p))
    for k in t:
        if k.startswith('sk_'):
            v = out.get(f'{tn}|{k[3:]}', t[k]).copy(); v[:, 1] += TB; out[f'{tn}|{k[3:]}'] = v
np.savez_compressed(OUT, **out); print('KEYS', len(out))
