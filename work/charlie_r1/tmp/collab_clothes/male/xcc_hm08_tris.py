# Dump the MPFB base-mesh body triangles (hm08 order, kept 'body' verts) -> male/hm08_tris.npy (xcc). Topology only.
import bpy, sys, numpy as np, addon_utils
addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
from bl_ext.user_default.mpfb.services import HumanService
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o)
base = HumanService.create_human(scale=0.1, feet_on_ground=True, mask_helpers=False)
bodyg = base.vertex_groups['body'].index
keep = np.array([any(g.group == bodyg for g in v.groups) for v in base.data.vertices]); kidx = np.flatnonzero(keep)
remap = -np.ones(len(keep), int); remap[kidx] = np.arange(len(kidx))
T = []
for p in base.data.polygons:
    vs = [remap[i] for i in p.vertices]
    if min(vs) < 0: continue
    for k in range(1, len(vs)-1): T.append((vs[0], vs[k], vs[k+1]))
np.save(sys.argv[-1], np.array(T, np.int64)); print('HM08TRIS', len(T), 'verts', len(kidx))
