# base_import.blend -> base_prep.blend: rotate 180 deg so she faces -Y (Blender) = +Z glTF (Godot cast convention).
import bpy,math
from mathutils import Matrix
if 'Icosphere' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Icosphere'])
M=Matrix.Rotation(math.pi,4,'Z')
for o in bpy.data.objects:
    if o.type=='MESH': o.data.transform(M,shape_keys=True); o.data.update()
    if o.type=='ARMATURE': o.data.transform(M)
bpy.context.view_layer.update()
f=bpy.data.objects['Face']
print('nose check: face min y', min(v.co.y for v in f.data.vertices), 'max y', max(v.co.y for v in f.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath='/home/jade/Documents/vibesong/work/jade_r12/base/base_prep.blend')
