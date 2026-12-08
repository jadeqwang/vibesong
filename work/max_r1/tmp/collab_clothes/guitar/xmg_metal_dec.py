# Decimate the guitar hardware (GuitarMetal: 157k verts, mostly screws/pegs/saddles) for the game build; strings are kept as they are.
# CPU Blender collapse on everything except the long string cylinders. usage (import): metal_decimated(V, F, tris=6000) -> V, N, F
# Result cached in guitar/build/metal_dec_<tris>.npz (keyed by the input size).
import os, subprocess, numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); BL = '/home/jade/opt/blender-4.5.17-linux-x64/blender'
SCRIPT = '''
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.ply_import(filepath=a[0])
o = bpy.context.selected_objects[0]; bpy.context.view_layer.objects.active = o
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.object.mode_set(mode="OBJECT")
n0 = len(o.data.polygons); m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(1.0, int(a[2]) / max(n0, 1)); m.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier="d")
bpy.ops.wm.ply_export(filepath=a[1], export_selected_objects=False, export_normals=False, export_uv=False, apply_modifiers=True, ascii_format=False)
print("METAL_DEC", n0, "->", len(o.data.polygons))
'''
def metal_decimated(V, F, tris=6000):
    cache = f'{HERE}/build/metal_dec_{tris}_{len(V)}.npz'
    if os.path.exists(cache): z = np.load(cache); return z['V'], z['N'], z['F']
    du = np.abs(V[F][:, :, 0] - np.roll(V[F][:, :, 0], 1, axis=1)).max(1); long = du > 0.1   # string faces (same test as thin_strings)
    tmp = f'{HERE}/build/_metal_tmp'; os.makedirs(tmp, exist_ok=True)
    trimesh.Trimesh(V, F[~long], process=False).export(f'{tmp}/in.ply'); open(f'{tmp}/dec.py', 'w').write(SCRIPT)
    r = subprocess.run(['nice', BL, '-b', '--offline-mode', '--factory-startup', '-P', f'{tmp}/dec.py', '--', f'{tmp}/in.ply', f'{tmp}/out.ply', str(tris)], capture_output=True, text=True)
    print([l for l in r.stdout.splitlines() if 'METAL_DEC' in l])
    d = trimesh.load(f'{tmp}/out.ply', process=False)
    sv = np.unique(F[long]); rm = -np.ones(len(V), int); rm[sv] = np.arange(len(sv)); Fs = rm[F[long]]
    V2 = np.concatenate([d.vertices, V[sv]]); F2 = np.concatenate([d.faces, Fs + len(d.vertices)])
    m = trimesh.Trimesh(V2, F2, process=False); N2 = m.vertex_normals.copy()
    np.savez(cache, V=V2, N=N2, F=F2); return V2, N2, F2
