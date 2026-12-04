import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
for o in bpy.data.objects:
    print(o.type,o.name,[round(x,3) for x in o.dimensions], 'parent',o.parent and o.parent.name)
    if o.type=='MESH':
        me=o.data
        print('  verts',len(me.vertices),'polys',len(me.polygons),'mats',[m.name for m in me.materials])
        if me.shape_keys: print('  keys',len(me.shape_keys.key_blocks),[k.name for k in me.shape_keys.key_blocks])
    if o.type=='ARMATURE':
        print('  bones',len(o.data.bones),[b.name for b in o.data.bones])
for im in bpy.data.images: print('IMG',im.name,im.size[:])
for m in bpy.data.materials:
    tex=[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if m.node_tree else []
    print('MAT',m.name,m.blend_method,tex)
bpy.ops.wm.save_as_mainfile(filepath='/home/jade/Documents/vibesong/work/jade_r12/base/base_import.blend')
