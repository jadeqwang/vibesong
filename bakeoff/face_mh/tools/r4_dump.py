"""r4_dump.py -- blender -b WD/s06_baked.blend -P r4_dump.py -- OUTDIR
Dumps everything the r4 paint/jaw tools need in plain numpy: per mesh object world verts, polygons, loop->vert, UVs,
shape keys (all), vertex-group weights (dense), armature bones (head/tail/parent, rest)."""
import bpy, sys, os, json, numpy as np
OUT = sys.argv[sys.argv.index('--') + 1]; os.makedirs(OUT, exist_ok=True)
info = {}
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name.startswith('facial_landmarks'): continue
    me = o.data; mw = np.array(o.matrix_world); n = len(me.vertices)
    V = np.empty(n * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    d = {'V': V, 'loopv': np.array([l.vertex_index for l in me.loops]), 'ploop': np.array([p.loop_start for p in me.polygons]),
         'pn': np.array([p.loop_total for p in me.polygons])}
    if me.uv_layers.active:
        uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); d['UV'] = uv.reshape(-1, 2)
    keys = []
    if me.shape_keys:
        for k in me.shape_keys.key_blocks:
            a = np.empty(n * 3); k.data.foreach_get('co', a); d['sk_' + k.name] = a.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]; keys.append(k.name)
    gn = [g.name for g in o.vertex_groups]; W = np.zeros((n, len(gn)), np.float32)
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    d['W'] = W
    np.savez_compressed(os.path.join(OUT, f'dump_{o.name}.npz'), **d)
    info[o.name] = {'keys': keys, 'groups': gn, 'mats': [m.name for m in me.materials],
                    'imgs': sorted({n_.image.filepath for m in me.materials if m and m.use_nodes for n_ in m.node_tree.nodes if n_.type == 'TEX_IMAGE' and n_.image}),
                    'mods': [(m.type, getattr(m, 'object', None) and m.object.name) for m in o.modifiers], 'parent': o.parent and o.parent.name}
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        mw = o.matrix_world
        info['ARM_' + o.name] = {b.name: {'head': list(mw @ b.head_local), 'tail': list(mw @ b.tail_local), 'parent': b.parent and b.parent.name, 'deform': b.use_deform} for b in o.data.bones}
json.dump(info, open(os.path.join(OUT, 'dump_info.json'), 'w'), indent=0, default=str)
print('DUMP done')
