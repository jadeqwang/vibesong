# Assemble Jade r12: base_prep.blend + face warp/textures + hair.blend + outfit.blend -> jade_r12.blend + jade_r12.glb
# Usage: blender -b base/base_prep.blend --python tools/assemble.py -- [out_tag]
import bpy,sys,os,json,numpy as np
T=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,T); import warp
R='/home/jade/Documents/vibesong/work/jade_r12'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
tag=args[0] if args else 'jade_r12'
arm=bpy.data.objects['Armature']; face=bpy.data.objects['Face']; body=bpy.data.objects['Body']

def warp_obj(ob):
    me=ob.data; n=len(me.vertices)
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            a=np.empty(n*3,'f'); kb.data.foreach_get('co',a); a=warp.F(a.reshape(-1,3).astype('d')); kb.data.foreach_set('co',a.ravel().astype('f'))
        a=np.empty(n*3,'f'); me.shape_keys.key_blocks[0].data.foreach_get('co',a); me.vertices.foreach_set('co',a)
    else:
        a=np.empty(n*3,'f'); me.vertices.foreach_get('co',a); a=warp.F(a.reshape(-1,3).astype('d')); me.vertices.foreach_set('co',a.ravel().astype('f'))
    me.update()
def shift_mat(ob,key,dz):
    me=ob.data; mi=[i for i,m in enumerate(me.materials) if key in m.name][0]
    vs=sorted({v for p in me.polygons if p.material_index==mi for v in p.vertices})
    for kb in me.shape_keys.key_blocks:
        for v in vs: kb.data[v].co.z+=dz
    for v in vs: me.vertices[v].co.z+=dz
def append_objs(path,names=None):
    with bpy.data.libraries.load(path) as (src,dst):
        dst.objects=[n for n in src.objects if (names is None or n in names)]
    out=[]
    for o in dst.objects:
        if o is None: continue
        bpy.context.scene.collection.objects.link(o); out.append(o)
    return out
def bind(ob):
    import re
    for g in ob.vertex_groups:
        b=re.sub(r'\.\d{3}$','',g.name)
        if b!=g.name and b not in ob.vertex_groups and (b in arm.data.bones or b=='Root'): g.name=b
    for sl in ob.material_slots:
        if sl.material:
            b=re.sub(r'\.\d{3}$','',sl.material.name)
            if b!=sl.material.name and b in bpy.data.materials: sl.material=bpy.data.materials[b]
    for m in list(ob.modifiers):
        if m.type=='ARMATURE': ob.modifiers.remove(m)
    ob.parent=arm; md=ob.modifiers.new('Armature','ARMATURE'); md.object=arm
def add_bones(spec):
    if isinstance(spec,dict): spec=spec.get('bones',spec)
    if isinstance(spec,dict): spec=[dict(v,name=k) for k,v in spec.items()]
    bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
    eb=arm.data.edit_bones
    for b in spec:
        e=eb.new(b['name']); e.head=b['head']; e.tail=b['tail']
    for b in spec:
        eb[b['name']].parent=eb[b['parent']]
    bpy.ops.object.mode_set(mode='OBJECT')
def merge_group(ob,src,dst):
    if src not in ob.vertex_groups: return
    gs=ob.vertex_groups[src]; gd=ob.vertex_groups.get(dst) or ob.vertex_groups.new(name=dst)
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group==gs.index and g.weight>0: gd.add([v.index],g.weight,'ADD')
    ob.vertex_groups.remove(gs)

# ---- face
warp_obj(face)
# teeth: upper row 3.5 mm down so it shows in open mouths, lower row 2.5 mm down, both narrowed (corner tooth read as a fang)
def fix_teeth(ob):
    me=ob.data; mi=[i for i,m in enumerate(me.materials) if 'FaceMouth' in m.name][0]; uvl=me.uv_layers.active.data; up=set(); lo=set()
    for pl in me.polygons:
        if pl.material_index!=mi: continue
        for li in pl.loop_indices:
            u,v=uvl[li].uv
            if u<0.5 and v>0.5: (up if v>=0.75 else lo).add(me.loops[li].vertex_index)
    n=len(me.vertices)
    for kb in me.shape_keys.key_blocks:
        a=np.empty(n*3,'f'); kb.data.foreach_get('co',a); a=a.reshape(-1,3)
        for ids,dz,sx,dy in ((list(up),-0.005,0.82,0.0),(list(lo),-0.003,0.55,0.014)): a[ids,2]+=dz; a[ids,0]*=sx; a[ids,1]+=dy   # lower row hidden in the jaw: its ends read as fangs
        kb.data.foreach_set('co',a.ravel())
fix_teeth(face)
# bake a slightly lowered upper lid into the rest face (round staring eyes -> relaxed); blink/joy keys keep their absolute shape
LID=0.05
def _co(kb,n):
    a=np.empty(n*3,'f'); kb.data.foreach_get('co',a); return a
_kb=face.data.shape_keys.key_blocks; _n=len(face.data.vertices); _d=LID*(_co(_kb['Fcl_EYE_Close'],_n)-_co(_kb[0],_n))
for kb in _kb:
    if any(t in kb.name for t in ('EYE_Close','eyeBlink','EYE_Joy')): continue
    kb.data.foreach_set('co',_co(kb,_n)+_d)
face.data.vertices.foreach_set('co',_co(_kb[0],_n)); face.data.update()
shift_mat(face,'FaceBrow',-0.0095)
texdir=f'{R}/face/tex'
for m in bpy.data.materials:
    if not m.node_tree: continue
    p=f"{texdir}/{m.name.split('N00_')[-1]}.png"
    if os.path.exists(p):
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE': n.image=bpy.data.images.load(p)
# ---- outfit / body
meshes=[face]
of=f'{R}/outfit/outfit.blend'
if os.path.exists(of) and 'nooutfit' not in args:
    objs=append_objs(of,['JadeJacket','JadeTop','JadePants','JadeShoes','JadeHeadphones','JadeBodyTrim'])
    bpy.data.objects.remove(body); body=None
    for o in objs:
        if o.name=='JadeBodyTrim': warp_obj(o)
        bind(o); meshes.append(o)
    sp=f'{R}/outfit/spring_bones.json'
    if os.path.exists(sp): add_bones(json.load(open(sp)))
else:
    warp_obj(body); meshes.append(body)
hf=f'{R}/hair/hair.blend'
if os.path.exists(hf) and 'nohair' not in args:
    objs=append_objs(hf,['JadeHair'])
    for o in objs: bind(o); meshes.append(o)
    sp=f'{R}/hair/spring_bones.json'
    if os.path.exists(sp): add_bones(json.load(open(sp)))
for n in ('Hair001','Hairs','secondary'):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
# ---- drop the painted buzz-cut scalp layer (HairBack) wherever it is
import bmesh
for o in meshes:
    idx=[i for i,m in enumerate(o.data.materials) if m and 'HairBack' in m.name]
    if idx:
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in idx],context='FACES'); bm.to_mesh(o.data); bm.free()
hp=f'{texdir}/JadeHair.png'
if os.path.exists(hp) and 'JadeHair' in bpy.data.materials:
    for n in bpy.data.materials['JadeHair'].node_tree.nodes:
        if n.type=='TEX_IMAGE': n.image=bpy.data.images.load(hp)
# ---- longer neck (global, meshes + bones)
def g_obj(ob):
    me=ob.data; n=len(me.vertices)
    blocks=me.shape_keys.key_blocks if me.shape_keys else []
    for kb in blocks:
        a=np.empty(n*3,'f'); kb.data.foreach_get('co',a); kb.data.foreach_set('co',warp.G(a.reshape(-1,3).astype('d')).ravel().astype('f'))
    a=np.empty(n*3,'f'); me.vertices.foreach_get('co',a); me.vertices.foreach_set('co',warp.G(a.reshape(-1,3).astype('d')).ravel().astype('f')); me.update()
for o in meshes:
    if o.name not in ('JadeJacket','JadeTop','JadePants','JadeShoes','JadeHeadphones'): g_obj(o)
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
for e in arm.data.edit_bones:
    if e.name.startswith('Spring_Strap'): continue
    h=warp.G(np.array([list(e.head)]))[0]; t=warp.G(np.array([list(e.tail)]))[0]; e.head=h; e.tail=t
bpy.ops.object.mode_set(mode='OBJECT')
# ---- skeleton clean-up: merge secondary bones into parents, drop them, Mixamo names
drop=[b.name for b in arm.data.bones if ('transferable' in b.name or b.name.startswith('J_Sec'))]
par={b.name:b.parent.name for b in arm.data.bones if b.parent}
def keep_parent(n):
    while n in drop: n=par[n]
    return n
for o in meshes:
    for n in drop: merge_group(o,n,keep_parent(n))
    merge_group(o,'Root','J_Bip_C_Hips')
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
eb=arm.data.edit_bones
for n in drop+['Root']:
    if n in eb: eb.remove(eb[n])
# sensible tails for main chain (purely cosmetic) + end bones
h=eb['J_Bip_C_Head']; e=eb.new('HeadTop_End'); e.head=(h.head.x,h.head.y,1.60); e.tail=(h.head.x,h.head.y,1.66); e.parent=h
bpy.ops.object.mode_set(mode='OBJECT')
M={'J_Bip_C_Hips':'Hips','J_Bip_C_Spine':'Spine','J_Bip_C_Chest':'Spine1','J_Bip_C_UpperChest':'Spine2','J_Bip_C_Neck':'Neck','J_Bip_C_Head':'Head','J_Adj_L_FaceEye':'LeftEye','J_Adj_R_FaceEye':'RightEye'}
for s,S in (('L','Left'),('R','Right')):
    M.update({f'J_Bip_{s}_Shoulder':f'{S}Shoulder',f'J_Bip_{s}_UpperArm':f'{S}Arm',f'J_Bip_{s}_LowerArm':f'{S}ForeArm',f'J_Bip_{s}_Hand':f'{S}Hand',
              f'J_Bip_{s}_UpperLeg':f'{S}UpLeg',f'J_Bip_{s}_LowerLeg':f'{S}Leg',f'J_Bip_{s}_Foot':f'{S}Foot',f'J_Bip_{s}_ToeBase':f'{S}ToeBase'})
    for a,b in (('Thumb','Thumb'),('Index','Index'),('Middle','Middle'),('Ring','Ring'),('Little','Pinky')):
        for i in '123': M[f'J_Bip_{s}_{a}{i}']=f'{S}Hand{b}{i}'
for o in meshes:                       # rename vertex groups explicitly (appended objects are not auto-renamed reliably)
    for g in o.vertex_groups:
        if g.name in M: g.name=M[g.name]
for b in arm.data.bones:
    if b.name in M: b.name=M[b.name]
for o in meshes:
    for g in o.vertex_groups:
        if g.name in M: g.name=M[g.name]
    names={b.name for b in arm.data.bones}
    bad=[g.name for g in o.vertex_groups if g.name not in names]
    for n in bad: o.vertex_groups.remove(o.vertex_groups[n])
    if bad: print('removed',len(bad),'boneless groups from',o.name)
    if not any(m.type=='ARMATURE' for m in o.modifiers): bind(o)
print('BONES',len(arm.data.bones),[b.name for b in arm.data.bones])
for o in meshes: print('MESH',o.name,len(o.data.vertices),sum(len(p.vertices)-2 for p in o.data.polygons),[m.name for m in o.data.materials if m])
for m in bpy.data.materials:
    if any(k in m.name for k in ('EyeIris','EyeHighlight','FaceBrow','FaceEyelash','FaceEyeline')): m.blend_method='BLEND'
    elif 'N00' in m.name: m.blend_method='OPAQUE'
os.makedirs(f'{R}/build',exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{R}/build/{tag}.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in meshes+[arm]: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{R}/build/{tag}.glb',export_format='GLB',use_selection=True,export_yup=True,export_apply=False,export_morph=True,export_morph_normal=False,export_skins=True,export_animations=False,export_def_bones=False,export_image_format='AUTO')
print('EXPORTED')
