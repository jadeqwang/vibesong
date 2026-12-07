# dump Body basis coords of a fit_body blend -> npz (CPU only)
import bpy, numpy as np, sys
out = sys.argv[sys.argv.index('--') + 1]
o = bpy.data.objects['Body']; me = o.data; n = len(me.vertices)
kb = me.shape_keys.key_blocks[0] if me.shape_keys else None
a = np.empty(n * 3, 'f'); (kb.data if kb else me.vertices).foreach_get('co', a)
M = np.array(o.matrix_world); V = a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
me.calc_loop_triangles(); F = np.array([t.vertices[:] for t in me.loop_triangles])
np.savez(out, V=V, F=F); print('DUMP', out, V.shape)
