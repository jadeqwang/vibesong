"""s02_front.py: CPU Cycles orthographic front render of the head for 2D face landmark detection. Writes out/front.png + out/front_cam.json"""
import bpy, json, sys
from mathutils import Vector as V
OUT = sys.argv[sys.argv.index('--') + 1]
h = bpy.data.objects['Head']; mw = h.matrix_world
ps = [mw @ v.co for v in h.data.vertices]
ztop = max(p.z for p in ps); 
eyes = bpy.data.objects['Human.high-poly']; ec = sum((eyes.matrix_world @ v.co for v in eyes.data.vertices), V()) / len(eyes.data.vertices)
cz = ec.z - 0.03; ortho = 0.26
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = ortho
co = bpy.data.objects.new('FrontCam', cam); bpy.context.scene.collection.objects.link(co)
co.location = (0, -1.0, cz); co.rotation_euler = (1.5707963, 0, 0)
sc = bpy.context.scene; sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
sc.render.resolution_x = sc.render.resolution_y = 768; sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.6, 0.6, 0.62)
w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.55, 0.58, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
L = bpy.data.lights.new('k', 'SUN'); L.energy = 2.5; lo = bpy.data.objects.new('k', L); sc.collection.objects.link(lo); lo.rotation_euler = (1.2, 0.0, 0.35)
for o in bpy.data.objects:
    if o.name.startswith(('Human.teeth', 'Human.tongue')): o.hide_render = True
sc.render.filepath = OUT + '/front.png'
bpy.ops.render.render(write_still=True)
json.dump({'cx': 0.0, 'cz': cz, 'ortho': ortho, 'res': 768}, open(OUT + '/front_cam.json', 'w'))
