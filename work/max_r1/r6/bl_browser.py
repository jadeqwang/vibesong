# blender -b -P r6/bl_browser.py -- GLB OUTPNG : plain-PBR (glTF material) eye orbit, emulating the browser viewer (no Godot view gating)
import bpy,sys,math
a=sys.argv[sys.argv.index('--')+1:];glb,outp=a
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=glb)
sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
sc.render.resolution_x=360;sc.render.resolution_y=240;sc.render.film_transparent=False
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=1.0
for m in bpy.data.materials:
    m.surface_render_method='BLENDED' if m.blend_method=='BLEND' else m.surface_render_method
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=.16;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
import mathutils
tiles=[]
tgt=mathutils.Vector((0,-0.084,1.486))  # glTF +z forward -> blender -y
for yaw in (-85,-60,-30,0,15,30,60,85):
    r=.6;y=math.radians(yaw);co.location=tgt+mathutils.Vector((r*math.sin(y),-r*math.cos(y),0.03))
    d=tgt-co.location;co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=outp.replace('.png',f'_{yaw:+03d}.png');bpy.ops.render.render(write_still=True)
