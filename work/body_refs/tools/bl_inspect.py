# list objects / armature bones of an untrusted .blend (run with --disable-autoexec)
import bpy
for o in bpy.data.objects:
    if o.type in ('MESH','ARMATURE'):
        dg=bpy.context.evaluated_depsgraph_get()
        info=''
        if o.type=='MESH':
            try:
                e=o.evaluated_get(dg); me=e.to_mesh(); import mathutils
                ws=[e.matrix_world@v.co for v in me.vertices]
                if ws: info='nv=%d z %.3f..%.3f x %.3f..%.3f'%(len(ws),min(w.z for w in ws),max(w.z for w in ws),min(w.x for w in ws),max(w.x for w in ws))
                e.to_mesh_clear()
            except Exception as ex: info=str(ex)
        print('OBJ',o.type,o.name,'vis' if not o.hide_render else 'hid',info)
    if o.type=='ARMATURE':
        print('  bones',len(o.data.bones),[b.name for b in o.data.bones if any(k in b.name.lower() for k in ('shoulder','upper_arm','neck','head','spine','chest','clav','thigh','arm'))][:60])
