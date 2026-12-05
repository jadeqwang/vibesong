# blender -b SRC.blend -P tools/export_base.py -- OUT.npz
# dumps Body (basis + shape keys, tris, loop uvs, loop normals, materials, head weights), Eyes, and occluders, in GODOT coords (x, z, -y)
import bpy, sys, numpy as np, bmesh
out = sys.argv[sys.argv.index('--') + 1]
def G(a): a = np.asarray(a, np.float64).reshape(-1, 3); return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
def mesh_tris(o):
    me = o.data; me.calc_loop_triangles()
    n = len(me.loop_triangles)
    tv = np.zeros(n * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv)
    tl = np.zeros(n * 3, np.int32); me.loop_triangles.foreach_get('loops', tl)
    tm = np.zeros(n, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    tp = np.zeros(n, np.int32); me.loop_triangles.foreach_get('polygon_index', tp)
    V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V)
    d = dict(V=G(V), tri=tv.reshape(-1, 3), tri_loop=tl.reshape(-1, 3), tri_mat=tm, tri_poly=tp, mats=np.array([m.name for m in me.materials]))
    if me.uv_layers:
        uv = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); d['loop_uv'] = uv.reshape(-1, 2)
    ln = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get('vector', ln); d['loop_n'] = G(ln)
    lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); d['loop_v'] = lv
    return d
D = {}
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    d = mesh_tris(o)
    if o.data.shape_keys:
        names = []; arr = []
        for kb in o.data.shape_keys.key_blocks:
            a = np.zeros(len(o.data.vertices) * 3); kb.data.foreach_get('co', a); names.append(kb.name); arr.append(G(a))
        d['key_names'] = np.array(names); d['keys'] = np.stack(arr).astype(np.float32)
    # vertex group weights of interest
    for gname in ['mixamorig:Head', 'mixamorig:Neck', 'mixamorig:LeftEye', 'mixamorig:RightEye', 'ears', 'lips', 'head', 'Left', 'Right', 'helper-l-eye', 'helper-r-eye']:
        g = o.vertex_groups.get(gname)
        if g is None: continue
        w = np.zeros(len(o.data.vertices), np.float32)
        for v in o.data.vertices:
            for ge in v.groups:
                if ge.group == g.index: w[v.index] = ge.weight
        d['w_' + gname.replace('mixamorig:', '').replace('-', '_')] = w
    d['vg_names'] = np.array([g.name for g in o.vertex_groups])
    for k, v in d.items(): D[o.name + '/' + k] = v
arm = bpy.data.objects['Armature']
for b in arm.data.bones:
    if any(s in b.name for s in ['Head', 'Neck', 'Eye']): D['bone/' + b.name] = np.concatenate([G(b.head_local)[0], G(b.tail_local)[0]])
np.savez_compressed(out, **D)
print('EXPORTED', out, {k: (v.shape if hasattr(v, 'shape') else v) for k, v in D.items() if k.startswith('Body') or k.startswith('Eyes') or k.startswith('bone')})
