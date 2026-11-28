"""closeup.py -- in.blend|glb out_prefix cx cy cz size [views]: ortho close-ups (front,side,back,top) with grid params json."""
import bpy, sys, mathutils, json
a=sys.argv[sys.argv.index('--')+1:]
src,out=a[0],a[1]; c=mathutils.Vector(tuple(map(float,a[2:5]))); S=float(a[5]); views=a[6].split(',') if len(a)>6 else ['front','side','back']
if src.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE_NEXT'; R=768; sc.render.resolution_x=R; sc.render.resolution_y=R
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.8,0.8,0.8,1)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=S; cam.data.clip_end=100
D={'front':(0,-1,0),'side':(1,0,0),'back':(0,1,0),'top':(0,0,1),'lside':(-1,0,0)}
for v in views:
    d=mathutils.Vector(D[v]); cam.location=c+d*10
    cam.rotation_euler=(-d).to_track_quat('-Z','Y' if v!='top' else 'Y').to_euler()
    sc.render.filepath=f'{out}_{v}.png'; bpy.ops.render.render(write_still=True)
