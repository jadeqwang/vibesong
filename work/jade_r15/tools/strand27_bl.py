# blender -b build/TAG.blend -P tools/strand27_bl.py -- TAG [off=0.0015] : r24 temple fork. Builds the 'TempleStrand' hair-card mesh from build/TAG_strand27.npz / .png (tools/strand27.py):
# the Body skin faces of the front-facing temple (both sides) duplicated, lifted `off` m along the vertex normals in EVERY shape key (follows the skin through expressions; skinned like
# the Body = Head bone), uv = front-view projection, one material 'JadeTempleStrand' (look json: {"JadeTempleStrand": {"shader": "temple_strand"}}). Run after normsmooth24 /
# templenorm27, before export_base.py. Saves the blend and re-exports the glb. Gate W27_STRAND=1. Re-running replaces the object.
import bpy, bmesh, sys, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; Q = dict(x.split('=') for x in a[1:] if '=' in x); OFF = float(Q.get('off', 0.0015))
z = np.load(f'{W}/build/{TAG}_strand27.npz'); M = z['M']; fdir = z['fdir']; ec = z['ec']
old = bpy.data.objects.get('TempleStrand')
if old: bpy.data.objects.remove(old, do_unlink=True)
body = bpy.data.objects['Body']; V = z['V']; co = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1); me = bpy.data.meshes.new('TempleStrand')   # hanging sheet from strand27.py (model frame -> Blender)
me.from_pydata([tuple(map(float, x)) for x in co], [], [tuple(int(i) for i in t) for t in z['tri']]); me.update(); n = len(co)
uvl = me.uv_layers.new(name='UVMap'); lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); uvl.data.foreach_set('uv', z['uv'][lv].reshape(-1).astype(np.float64))
for p in me.polygons: p.use_smooth = True
ob = bpy.data.objects.new('TempleStrand', me); bpy.context.scene.collection.objects.link(ob); arm_ = bpy.data.objects['Armature']; ob.parent = arm_
vg = ob.vertex_groups.new(name='Head'); vg.add(list(range(n)), 1.0, 'REPLACE'); md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm_
for ca in list(me.color_attributes): me.color_attributes.remove(ca)
img = bpy.data.images.get('strand27') or bpy.data.images.load(f'{W}/build/{TAG}_strand27.png'); img.name = 'strand27'; img.filepath = f'{W}/build/{TAG}_strand27.png'; img.reload(); img.pack()
mat = bpy.data.materials.get('JadeTempleStrand') or bpy.data.materials.new('JadeTempleStrand'); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes.get('Principled BSDF')
tx = nt.nodes.get('Image Texture') or nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])
try: mat.blend_method = 'BLEND'
except Exception: pass
me.materials.clear(); me.materials.append(mat)
for p in me.polygons: p.material_index = 0
print(f'STRAND27BL {TAG} verts {n} faces {len(me.polygons)} (hanging sheet, Head bone, no keys)')
bpy.ops.wm.save_mainfile()
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', **({'export_vertex_color': 'ACTIVE', 'export_all_vertex_colors': False} if 'o24' in body.data.color_attributes else {}))
print('STRAND27BL exported', TAG)
