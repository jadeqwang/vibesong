# Export evaluated (current pose) visible GEO meshes + key bone heads from an untrusted .blend (run with --disable-autoexec).
# coords converted to glTF convention: x = Blender x, y = Blender z (up), z = -Blender y (forward)
import bpy, sys, numpy as np, re
out = sys.argv[sys.argv.index('--')+1]; skip = sys.argv[sys.argv.index('--')+2].split(',')
dg = bpy.context.evaluated_depsgraph_get(); D = {}
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.name.startswith('GEO') or o.hide_render or o.hide_get(): continue
    if any(s and s in o.name for s in skip): continue
    e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles()
    V = np.array([tuple(e.matrix_world @ v.co) for v in me.vertices]); T = np.array([tuple(t.vertices) for t in me.loop_triangles], dtype=np.int32)
    if len(V)==0: continue
    V = np.stack([V[:,0], V[:,2], -V[:,1]], 1)
    k = re.sub(r'[^A-Za-z0-9_]', '_', o.name); D['V_'+k] = V; D['T_'+k] = T; e.to_mesh_clear()
for a in bpy.data.objects:
    if a.type != 'ARMATURE' or not a.name.startswith('RIG'): continue
    for b in a.data.bones:
        n = b.name
        if n.startswith('DEF-') or n.startswith('ORG-') or n in ('Neck','Head'):
            h = a.matrix_world @ b.head_local; t = a.matrix_world @ b.tail_local
            D['B_'+re.sub(r'[^A-Za-z0-9_]', '_', n)] = np.array([[h.x, h.z, -h.y], [t.x, t.z, -t.y]])
np.savez_compressed(out, **D); print('EXPORTED', out, len([k for k in D if k.startswith('V_')]), 'meshes', len([k for k in D if k.startswith('B_')]), 'bones')
