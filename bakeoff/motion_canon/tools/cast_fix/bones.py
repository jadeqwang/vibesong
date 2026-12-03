import bpy, sys, json
a = sys.argv[sys.argv.index('--') + 1:]
if a[0].endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=a[0])
else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
for o in bpy.data.objects: print('OBJ', o.name, o.type, o.parent.name if o.parent else None, [m.type for m in getattr(o, 'modifiers', [])])
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
for b in arm.data.bones:
    if any(k in b.name for k in a[1].split(',')): print(b.name, [round(x, 4) for x in b.head_local], [round(x, 4) for x in b.tail_local], round(b.roll if hasattr(b,'roll') else 0,3))
