import bpy, sys
for o in bpy.data.objects:
    if o.type=='ARMATURE':
        print('ARM', o.name)
        for b in o.data.bones:
            if any(k in b.name for k in ('Shoulder','LeftArm','LeftForeArm','Neck','Spine2','Head')) and 'Right' not in b.name and 'Index' not in b.name:
                print(' %-14s head %s tail %s' % (b.name, tuple(round(x,4) for x in b.head_local), tuple(round(x,4) for x in b.tail_local)))
