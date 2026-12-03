# usage: blender -b -P sheet.py -- outdir a.obj b.obj ...  -> outdir/<name>_front.png, _q34.png (CPU workbench wireframe)
import bpy, sys, math, os
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]; outdir=argv[0]; files=argv[1:]
os.makedirs(outdir,exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='FLAT'; sc.display.shading.color_type='OBJECT'
sc.render.resolution_x=800; sc.render.resolution_y=800
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); w.color=(1,1,1); sc.world=w
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=0.15
for f in files:
    for o in list(bpy.data.objects):
        if o.type=='MESH': bpy.data.objects.remove(o)
    bpy.ops.wm.obj_import(filepath=f, forward_axis='Y', up_axis='Z')
    base=bpy.context.selected_objects[0]; base.color=(0.9,0.9,0.9,1)
    wf=base.copy(); wf.data=base.data; sc.collection.objects.link(wf); wf.color=(0,0,0,1)
    m=wf.modifiers.new('wf','WIREFRAME'); m.thickness=0.0004; m.use_replace=True; m.offset=1
    mn=Vector(base.bound_box[0]);mx=Vector(base.bound_box[6]);c=(mn+mx)/2+Vector((0,0,0.0))
    nm=os.path.splitext(os.path.basename(f))[0]
    for name,ang in (('front',0),('q34',40)):
        a=math.radians(ang); cam.location=c+Vector((math.sin(a)*0.8,-math.cos(a)*0.8,0))
        cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f"{outdir}/{nm}_{name}.png"; bpy.ops.render.render(write_still=True)
