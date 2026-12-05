import bpy, numpy as np
b = bpy.data.objects['Body']; me = b.data; co = np.array([v.co[:] for v in me.vertices])
for name, p in (('upper lid', (-0.038, -0.095, 1.490)), ('lower lid', (-0.038, -0.093, 1.468)), ('forehead', (0, -0.09, 1.56)), ('cheek', (-0.04, -0.09, 1.44))):
    i = int(np.argmin(np.linalg.norm(co - np.array(p), axis=1))); print('VG', name, i, [(b.vertex_groups[g.group].name, round(g.weight, 2)) for g in me.vertices[i].groups])
print('BONES', [bn.name for bn in bpy.data.objects['Armature'].data.bones if any(k in bn.name.lower() for k in ('eye', 'head', 'lid', 'mid'))])
