"""Blender: Poly Haven 'Stationery Supplies' (CC0, Mateusz Sadek) pencil_new_a -> two canon pencils (real size 19.4 cm x 7.9 mm).
Zones by position along the pencil axis (mesh-local x): lead | sharpened wood cone | yellow hex body | metal ferrule | eraser.
pink pencil: pink eraser + graphite lead; blue pencil: blue eraser + rainbow (multicolour) core.
Output: build/pencil_pink.glb, build/pencil_blue.glb in a canonical frame: axis +Y, eraser end at y=0 pointing UP (+Y), tip at y=-L.
usage: blender -b -P pencil_lib.py"""
import bpy, bmesh, math
from mathutils import Vector, Matrix
HERE = '/home/jade/Documents/vibesong/work/jade_bun/3d'
SRC = HERE + '/dl/polyhaven_stationery_supplies/stationery_supplies_2k.gltf'
srgb = lambda c: tuple((x / 255) ** 2.2 for x in c) + (1,)
COL = dict(PencilYellow=(242, 168, 38), PencilWood=(228, 192, 150), PencilFerrule=(178, 178, 172), PencilGraphite=(55, 55, 60),
           PencilPinkEraser=(240, 122, 150), PencilBlueEraser=(70, 140, 235),
           PencilRainbowR=(230, 50, 50), PencilRainbowY=(245, 210, 40), PencilRainbowG=(40, 180, 80), PencilRainbowB=(50, 100, 230))
def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = srgb(COL[n]); b.inputs['Roughness'].default_value = 0.6
    return m
for kind in ('pink', 'blue'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC)
    for o in list(bpy.data.objects):
        if o.name != 'stationery_supplies_pencil_new_a': bpy.data.objects.remove(o)
    o = bpy.data.objects['stationery_supplies_pencil_new_a']; o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    me = o.data; xs = [v.co.x for v in me.vertices]; x0, x1 = min(xs), max(xs); L = x1 - x0
    names = ['PencilYellow', 'PencilWood', 'PencilFerrule', 'PencilGraphite' if kind == 'pink' else 'PencilRainbowR',
             'PencilPinkEraser' if kind == 'pink' else 'PencilBlueEraser'] + (['PencilRainbowY', 'PencilRainbowG', 'PencilRainbowB'] if kind == 'blue' else [])
    me.materials.clear()
    for n in names: me.materials.append(mat(n))
    idx = {n: i for i, n in enumerate(names)}
    for p in me.polygons:
        c = p.center; x = c.x
        if x > 0.0855: z = names[4]
        elif x > 0.0690: z = 'PencilFerrule'
        elif x > -0.0815: z = 'PencilYellow'
        elif x > -0.0965: z = 'PencilWood'
        else:
            if kind == 'pink': z = 'PencilGraphite'
            else: z = ['PencilRainbowR', 'PencilRainbowY', 'PencilRainbowG', 'PencilRainbowB'][int(((math.atan2(c.z, c.y) + math.pi) / (2 * math.pi)) * 4) % 4]
        p.material_index = idx[z]
    # canonical frame: eraser end (x1) at origin, axis -> +Y up (eraser up); Blender +Z up == glTF +Y up
    me.transform(Matrix.Translation((-x1, 0, 0)))
    me.transform(Matrix.Rotation(math.radians(-90), 4, 'Y'))   # +x -> +z (Blender up)
    print(kind, 'length', round(L, 4), 'x0 x1', round(x0, 4), round(x1, 4))
    bpy.ops.export_scene.gltf(filepath=f'{HERE}/build/pencil_{kind}.glb', export_format='GLB', use_selection=True, export_apply=True)
