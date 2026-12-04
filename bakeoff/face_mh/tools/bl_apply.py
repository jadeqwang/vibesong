"""bl_apply.py -- blender -b in.blend -P bl_apply.py -- INDIR OUT.blend [obj names...]
Sets each named object's vertices from INDIR/<name>_V.npy (world space, same order as bl_dump), identity transform.
Shape keys (if any) are dropped first: fitted heads are rebuilt as a new basis."""
import bpy, sys, os, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
IN, OUT = a[0], a[1]; names = a[2:] or [o.name for o in bpy.data.objects if o.type == 'MESH']
for n in names:
    p = os.path.join(IN, n + '_V.npy')
    if not os.path.exists(p): print('SKIP', n); continue
    o = bpy.data.objects[n]; V = np.load(p)
    if o.data.shape_keys: o.shape_key_clear()
    o.matrix_world.identity(); o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); o.data.update()
    print('APPLY', n, V.shape)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
