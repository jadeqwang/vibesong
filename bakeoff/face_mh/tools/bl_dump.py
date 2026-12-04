"""bl_dump.py -- blender -b file.blend -P bl_dump.py -- OUTDIR [obj names...]
Dumps each mesh object's world-space vertices (OUTDIR/<name>_V.npy) and polygons (OUTDIR/<name>_F.json) so the geometry
fitting runs in plain Python (no GPU lock). bl_apply.py writes fitted vertices back in the same order."""
import bpy, sys, os, json, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
OUT = a[0]; names = a[1:] or [o.name for o in bpy.data.objects if o.type == 'MESH']
os.makedirs(OUT, exist_ok=True)
for n in names:
    o = bpy.data.objects[n]; me = o.data; mw = np.array(o.matrix_world)
    V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    V = V @ mw[:3, :3].T + mw[:3, 3]
    np.save(os.path.join(OUT, n + '_V.npy'), V)
    json.dump([list(p.vertices) for p in me.polygons], open(os.path.join(OUT, n + '_F.json'), 'w'))
    groups = {g.name: [] for g in o.vertex_groups}
    for v in me.vertices:
        for g in v.groups:
            if g.weight > 0.5: groups[o.vertex_groups[g.group].name].append(v.index)
    json.dump(groups, open(os.path.join(OUT, n + '_G.json'), 'w'))
    print('DUMP', n, V.shape)
    if me.uv_layers.active:
        uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv)
        np.save(os.path.join(OUT, n + '_UV.npy'), uv.reshape(-1, 2))
