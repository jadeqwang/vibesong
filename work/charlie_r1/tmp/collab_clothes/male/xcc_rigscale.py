# uniform scale of a rig npz about the floor origin (Blender frame, feet at z=0): xcc_rigscale.py IN.npz OUT.npz s
# Used for xcc_mb* (Jade 12-07: Charlie's body = Max's body, rig_m): same mesh/proportions, only a uniform scale.
import sys, numpy as np
IN, OUT, s = sys.argv[1], sys.argv[2], float(sys.argv[3])
R = dict(np.load(IN)); R['V'] = R['V']*s; R['heads'] = R['heads']*s; R['tails'] = R['tails']*s
M = R['mats'].copy(); M[:, :3, 3] *= s; R['mats'] = M
np.savez(OUT, **R); print('RIGSCALE', IN, OUT, s, 'height', R['V'][:, 2].max())
