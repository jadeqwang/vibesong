"""Call install() inside the open Charlie character blend before export."""
from pathlib import Path
import bpy

HERE = Path(__file__).resolve().parent
NAMES = ('CharlieCurls', 'CharlieCap')
# Rest-space coordinates in the wrapped MakeHuman frame (metres).
ROOTS = {
    'CurlTemple.L': ((.089,-.061,1.525), (.101,-.046,1.45)),
    'CurlTemple.R': ((-.089,-.061,1.525), (-.101,-.046,1.45)),
    'CurlNape.L': ((.068,.041,1.491), (.074,.058,1.416)),
    'CurlNape.R': ((-.068,.041,1.491), (-.074,.058,1.416)),
    'CurlNape.C': ((0,.080,1.49), (0,.077,1.415)),
}

def install(armature=None, library=None):
    arm = armature or bpy.data.objects['Armature']
    if any(bpy.data.objects.get(n) for n in NAMES):
        raise ValueError('An accessory object is already present in this scene')
    library = Path(library or HERE / 'hair.blend')
    with bpy.data.libraries.load(str(library)) as (src,dst):
        assert all(n in src.objects for n in NAMES)
        dst.objects = list(NAMES)
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    head = arm.data.edit_bones['Head']
    for name,(root,tip) in ROOTS.items():
        bone = arm.data.edit_bones.get(name) or arm.data.edit_bones.new(name)
        bone.parent = head
        bone.head, bone.tail = root,tip
        bone.use_deform = True
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in dst.objects:
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = arm
        mod=ob.modifiers.new('Head and curl weights', 'ARMATURE')
        mod.object=arm
    return tuple(dst.objects)
