import bpy, sys, numpy as np, importlib
out = sys.argv[-1]
import addon_utils
mods = [m.__name__ for m in addon_utils.modules() if 'mpfb' in m.__name__]
print('MODS', mods)
name = mods[0]
addon_utils.enable(name, default_set=True)
HS = importlib.import_module(name + '.services.humanservice').HumanService
bm = HS.create_human()
print('BASEMESH', bm.name, len(bm.data.vertices), len(bm.data.edges))
V = np.array([v.co[:] for v in bm.data.vertices]); E = np.array([e.vertices[:] for e in bm.data.edges])
G = {g.name: np.array([v.index for v in bm.data.vertices if any(x.group == g.index for x in v.groups)]) for g in bm.vertex_groups}
np.savez(out, V=V, E=E, **{'g_'+k: v for k, v in G.items()})
print('GROUPS', {k: len(v) for k, v in G.items() if k.startswith('helper') or k in ('body', 'HelperGeometry')})
