import bpy, numpy as np
def dump(tag):
    out = {}
    for nm in ('Body', 'Lash', 'Eyes'):
        o = next((x for x in bpy.data.objects if x.type == 'MESH' and x.name.split('.')[0] == nm), None)
        if o is None: print(tag, nm, 'missing'); continue
        M = np.array(o.matrix_world); n = len(o.data.vertices)
        def W(kb):
            c = np.zeros(n * 3); kb.foreach_get('co', c); c = c.reshape(-1, 3); return c @ M[:3, :3].T + M[:3, 3]
        base = W(o.data.vertices); out[nm] = dict(base=base)
        if o.data.shape_keys and 'x_blink' in o.data.shape_keys.key_blocks: out[nm]['xb'] = W(o.data.shape_keys.key_blocks['x_blink'].data)
        print(tag, nm, 'verts', n, 'world bbox', base.min(0).round(4), base.max(0).round(4), 'parent', o.parent.name if o.parent else None, 'scale', np.array(o.scale).round(3))
    return out
a = dump('BLEND')
# front-most point of the closed lids near the right eye, and of the closed-eye card
def front(d, key):
    P = d[key]; m = (np.abs(P[:, 0] + 0.038) < 0.012) & (np.abs(P[:, 2] - 1.478) < 0.008); return P[m][:, 1].min() if m.any() else None
print('BLEND front y (Blender -y = forward): body lids', front(a['Body'], 'xb'), 'lash', front(a['Lash'], 'xb'))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='/home/jade/Documents/vibesong/work/jade_r15/build/h3.glb')
g = dump('GLB')
print('GLB front y: body lids', front(g['Body'], 'xb'), 'lash', front(g['Lash'], 'xb'))
