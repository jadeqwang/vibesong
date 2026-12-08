# fresh non-overlapping UVs (Blender Smart UV Project) for a garment npz: blender -b --factory-startup -P tools/bl_uv.py -- IN.npz OUT.npz
import bpy, sys, numpy as np, math
a = sys.argv[sys.argv.index('--') + 1:]; G = dict(np.load(a[0], allow_pickle=True))
ANG = float(a[2]) if len(a) > 2 else 66.0
V = G['V']; F = G['F'].astype(int)
ku, kinv = np.unique(np.round(V / 1e-5).astype(np.int64), axis=0, return_inverse=True); kinv = kinv.ravel()
Vw = np.zeros((kinv.max() + 1, 3)); Vw[kinv] = V; Fw = kinv[F]; okf = (Fw[:, 0] != Fw[:, 1]) & (Fw[:, 1] != Fw[:, 2]) & (Fw[:, 0] != Fw[:, 2])
me = bpy.data.meshes.new('g'); me.from_pydata(Vw.tolist(), [], Fw[okf].tolist()); me.update()
ob = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(ANG), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
uv = np.zeros((len(me.loops), 2)); me.uv_layers.active.data.foreach_get('uv', uv.ravel())
assert len(me.polygons) == okf.sum(), (len(me.polygons), okf.sum())
UV = np.zeros((len(F), 3, 2)); fi = np.flatnonzero(okf)
for p in me.polygons: UV[fi[p.index]] = uv[p.loop_start:p.loop_start + 3]
G['UV'] = UV; np.savez(a[1], **G); print('UVOK', len(F))
