"""garments IN.npz + {name: gfit.npz} -> OUT.npz with fitted rest verts (xcc). usage: applyfit.py IN OUT name=fit.npz ..."""
import sys, numpy as np
G = dict(np.load(sys.argv[1]))
for a in sys.argv[3:]:
    n, f = a.split('='); G[n+'/V'] = np.load(f)['V']
np.savez(sys.argv[2], **G)
