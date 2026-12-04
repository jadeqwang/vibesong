# blender -b build/TAG.blend -P tools_d/post.py -- TAG [nohair] [nophones]   : r13d scene edits after the wrap: swap in the generated-mesh hair (hair_d), optional headphone removal. Saves in place.
import bpy, sys, os, json
R = '/home/jade/Documents/vibesong/work/jade_r13_mh'; H = f'{R}/hair_d'
a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for o in list(bpy.data.objects):
    if o.name.startswith('JadeHair') or ('nophones' in a and o.name.startswith('JadeHeadphones')): bpy.data.objects.remove(o)
if 'nohair' not in a:
    with bpy.data.libraries.load(f'{H}/hair.blend') as (src, dst): dst.objects = [n for n in src.objects if n.startswith('JadeHair')]
    spec = json.load(open(f'{H}/spring_bones.json'))['bones']
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
    for k, b in spec.items():
        if k not in eb: e = eb.new(k); e.head = b['head']; e.tail = b['tail']
    for k, b in spec.items(): eb[k].parent = eb[b['parent']]
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = arm; md = o.modifiers.new('Armature', 'ARMATURE'); md.object = arm
bpy.ops.wm.save_mainfile()
print('POST', TAG, [o.name for o in bpy.data.objects if o.type == 'MESH'])
