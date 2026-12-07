import bpy, sys, numpy as np
b = bpy.data.objects['Body']; out = sys.argv[-1]
V = np.array([v.co[:] for v in b.data.vertices]); E = np.array([e.vertices[:] for e in b.data.edges])
G = {g.name: np.array([v.index for v in b.data.vertices if any(x.group == g.index for x in v.groups)]) for g in b.vertex_groups if g.name.startswith('helper') or g.name in ('body','HelperGeometry')}
np.savez(out, V=V, E=E, **{'g_'+k: v for k, v in G.items()})
print('GROUPS', {k: len(v) for k, v in G.items()})
