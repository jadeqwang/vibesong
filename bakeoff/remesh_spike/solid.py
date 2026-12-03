import bpy, math, sys
from mathutils import Vector
bpy.ops.import_scene.gltf(filepath="/home/jade/Documents/vibesong/bakeoff/common/characters/jade_down.glb")
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'
sc.render.resolution_x=800; sc.render.resolution_y=800
for o in bpy.data.objects:
    if o.type=='MESH' and o.name not in('body','hair_down'): o.hide_render=True
    if o.type=='ARMATURE': o.hide_render=True
bpy.data.objects['hair_down'].hide_render = (sys.argv[-1]=='nohair')
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=0.35
co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
c=Vector((0,0,1.5)); co.location=c+Vector((0,-1,0)); co.rotation_euler=(math.pi/2,0,0)
sc.render.filepath="/tmp/claude-1000/solid_%s.png"%sys.argv[-1]; bpy.ops.render.render(write_still=True)
