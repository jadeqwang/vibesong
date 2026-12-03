"""diag.py -- blender -b -P diag.py -- in.glb out_prefix
Face diagnosis renders of a smooth cast glTF (read-only on the input): lit / albedo-only / wireframe close-ups at
front, 3/4 and side, plus head-region mesh stats (islands, edge-length spread, shape keys) and the face's UV-atlas crop."""
import bpy, bmesh, sys, json, math, mathutils, os
a=sys.argv[sys.argv.index('--')+1:]; src,out=a[0],a[1]
C=mathutils.Vector((0,-0.06,float(os.environ.get('CZ','1.445')))); S=float(os.environ.get('OS','0.17'))   # face centre (Blender Z-up, face looks -Y), ortho size
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
body=[o for o in bpy.data.objects if o.type=='MESH'][0]
# --- stats on the head region (rest pose)
me=body.data; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
inhead=lambda v: v.co.z>1.36 and v.co.y<0.02 and abs(v.co.x)<0.11
hv=[v for v in bm.verts if inhead(v)]
el=[e.calc_length() for e in bm.edges if inhead(e.verts[0]) and inhead(e.verts[1])]
el.sort(); n=len(el)
# islands among head faces
hf=set(f.index for f in bm.faces if all(inhead(v) for v in f.verts))
seen=set(); isl=[]
fl={f.index:f for f in bm.faces}
for fi in hf:
    if fi in seen: continue
    st=[fi]; seen.add(fi); cnt=0
    while st:
        f=fl[st.pop()]; cnt+=1
        for e in f.edges:
            for g in e.link_faces:
                if g.index in hf and g.index not in seen: seen.add(g.index); st.append(g.index)
    isl.append(cnt)
isl.sort(reverse=True)
uvl=bm.loops.layers.uv.active; us=[l[uvl].uv for f in bm.faces if f.index in hf for l in f.loops]
# face front only for the uv crop
ff=[f for f in bm.faces if all(inhead(v) and v.co.y<-0.05 and 1.40<v.co.z<1.52 and abs(v.co.x)<0.07 for v in f.verts)]
fu=[l[uvl].uv.copy() for f in ff for l in f.loops]
st={'head_verts':len(hv),'head_faces':len(hf),'edge_len_mm':{'p5':1000*el[n//20],'p50':1000*el[n//2],'p95':1000*el[19*n//20],'max':1000*el[-1]},
    'head_islands':len(isl),'island_sizes_top':isl[:8],'islands_under_20_faces':sum(1 for i in isl if i<20),
    'shape_keys':(me.shape_keys and [k.name for k in me.shape_keys.key_blocks]) or [],
    'materials':[m.name for m in me.materials],
    'face_uv_bbox':[min(u.x for u in fu),min(u.y for u in fu),max(u.x for u in fu),max(u.y for u in fu)] if fu else None,
    'face_front_faces':len(ff)}
# uv islands touched by the face front
json.dump(st,open(out+'_stats.json','w'),indent=1); print('STATS',json.dumps(st))
bm.free()
import os
if os.environ.get('STATSONLY'):
    im=[i for i in bpy.data.images if i.size[0]>=4096][0]; im.filepath_raw=out+'_atlas.png'; im.file_format='PNG'; im.save(); sys.exit(0)
# --- scene
sc=bpy.context.scene; sc.render.resolution_x=sc.render.resolution_y=int(os.environ.get('RES','640'))
# CPU Cycles: no GPU use (the GPU lock queue belongs to the Godot renders)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('SPP','24')); sc.cycles.use_denoising=True
sc.cycles.max_bounces=3
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.55,0.55,0.58,1)
w.node_tree.nodes['Background'].inputs[1].default_value=0.6
def light(name,rot,e):
    L=bpy.data.objects.new(name,bpy.data.lights.new(name,'SUN')); L.data.energy=e; L.rotation_euler=rot; sc.collection.objects.link(L); return L
light('key',(math.radians(60),0,math.radians(-35)),3.0); light('rim',(math.radians(60),0,math.radians(160)),1.5)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=S; cam.data.clip_end=100
views={'front':0,'q34':-35,'side':-90}
def shoot(tag):
    for v,yaw in views.items():
        d=mathutils.Vector((math.sin(math.radians(yaw)),-math.cos(math.radians(yaw)),0))
        cam.location=C+d*3; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{out}_{tag}_{v}.png'; bpy.ops.render.render(write_still=True)
shoot('lit')
# albedo only: swap every material's output to an emission of its base colour
orig={}
for m in body.data.materials:
    nt=m.node_tree; outn=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; bsdf=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED']
    if not bsdf: continue
    em=nt.nodes.new('ShaderNodeEmission'); src_in=bsdf[0].inputs['Base Color']
    if src_in.links: nt.links.new(src_in.links[0].from_socket, em.inputs[0])
    else: em.inputs[0].default_value=src_in.default_value
    orig[m.name]=outn.inputs[0].links[0].from_socket; nt.links.new(em.outputs[0], outn.inputs[0])
shoot('albedo')
# wire overlay over albedo
wo=body.copy(); wo.data=body.data.copy(); sc.collection.objects.link(wo)
mw=bpy.data.materials.new('wire'); mw.use_nodes=True; nt=mw.node_tree; nt.nodes.clear()
o2=nt.nodes.new('ShaderNodeOutputMaterial'); e2=nt.nodes.new('ShaderNodeEmission'); e2.inputs[0].default_value=(0,0,0,1); nt.links.new(e2.outputs[0],o2.inputs[0])
wo.data.materials.clear(); wo.data.materials.append(mw)
for p in wo.data.polygons: p.material_index=0
md=wo.modifiers.new('w','WIREFRAME'); md.thickness=0.00025; md.use_even_offset=False
wo.modifiers.move(len(wo.modifiers)-1,0) if False else None
shoot('wire')
