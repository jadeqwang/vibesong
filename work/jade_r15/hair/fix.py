# Blender: reshape the existing JadeHair shell so it follows the reference hairline and clears the face.
#   blender -b ../build/jade_r15.blend -P fix.py -- TAG   -> out/TAG.npz (preview), out/TAG.glb (full character), out/TAG_hair.blend (JadeHair only)
# The source blend is never saved.
import sys; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair'); from geo import *
import os, json
TAG=sys.argv[sys.argv.index('--')+1]; PRM=dict(nsm=4, earx=0.089, ycut=0.012, zero=14, d0=0.004, S0=0.045, zlo=1.47, zhi=1.51, R=0.06, bsm=20, iters=4, relax=3, ear_clear=0.004, ero=3, glb=1)
for a in sys.argv[sys.argv.index('--')+2:]:
    k,v=a.split('='); PRM[k]=float(v)
os.makedirs(H+'/out',exist_ok=True); log=[]
def say(*a):
    s=' '.join(str(x) for x in a); print('FIX',s); log.append(s)
ho=bpy.data.objects['JadeHair']; bo=bpy.data.objects['Body']
bv,bt=mesh_np(bo); hv0,ht0=mesh_np(ho); say('in tris',len(ht0),'verts',len(hv0))
# ---- head skin: full body BVH (inside tests, occlusion) and an ear-less skull BVH (hugging)
TB=bvh(bv,bt); tc=bv[bt].mean(1)
ear=(np.abs(bv[bt][:,:,0]).max(1)>PRM['earx'])&(np.abs(tc[:,0])>0.074)&(tc[:,1]>-0.022)&(tc[:,1]<0.06)&(tc[:,2]>1.41)&(tc[:,2]<1.51)
head=(bv[bt][:,:,2].min(1)>1.30)
TS=bvh(bv,bt[head&~ear]); say('ear tris',int((ear&head).sum()))
F=np.load(H+'/field.npz'); FS=F['S']; FL=F['lab'].copy()
ear_s=(np.abs(FS[:,0])>0.074)&(FS[:,1]>-0.022)&(FS[:,1]<0.06)&(FS[:,2]>1.41)&(FS[:,2]<1.51)
def eroded(vn,ero):
    m=P[vn+'_face'].copy()
    for _ in range(int(ero)): m=m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)
    return m
# compromise between the turnaround's views (they disagree by ~2 cm at the temple): a skin sample that the same-side profile shows as
# clearly face (more than `zero` px inside the face outline) is skin, whatever the front view voted
FN=F['N']; nfl=0
for vn in ('head_profile_l','head_profile_r'):
    c=cam(vn); d=camdir(c); f,ok=mask_at(eroded(vn,PRM['zero']),proj(c,FS))
    for i in np.where(f&ok&(FL==2)&(FN@d>0.05)&(FS[:,0]*d[0]>0.02))[0]:
        if TB.ray_cast(Vector(FS[i]+FN[i]*2e-4),Vector(d))[0] is None: FL[i]=1; nfl+=1
say('field: samples flipped to skin by the profile views',nfl)
kd_skin=KDTree(int((FL==1).sum())); kd_hair=KDTree(int((FL==2).sum())); kd_all=KDTree(len(FS))
for n,(kd,m) in enumerate(((kd_skin,FL==1),(kd_hair,FL==2),(kd_all,FL>0))):
    for i in np.where(m)[0]: kd.insert(Vector(FS[i]),int(i))
    kd.balance()
def sfield(q):
    '''signed distance (m) of skin points q to the reference hairline: + inside the hair-covered region; and unit direction pointing deeper into hair'''
    s=np.zeros(len(q)); g=np.zeros((len(q),3))
    for i,p in enumerate(q):
        P_=Vector(p); _,j,_=kd_all.find(P_)
        if FL[j]==2: co,_,d=kd_skin.find(P_); s[i]=d; g[i]=(P_-co)
        else: co,_,d=kd_hair.find(P_); s[i]=-d; g[i]=(co-P_)
    return s,g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def closest(T,v):
    q=np.zeros_like(v); n=np.zeros_like(v); d=np.zeros(len(v))
    for i,p in enumerate(v):
        co,no,_,dist=T.find_nearest(Vector(p)); q[i]=co; n[i]=no; d[i]=dist
    off=v-q; sign=np.where((off*n).sum(1)<0,-1.0,1.0)
    return q,n,d*sign
def boundary(t,nv):
    E,c=edges_of(t); b=np.zeros(nv,bool); b[E[c==1].ravel()]=True; return b,E
def drop_small(v,t,minf=150):
    # remove faces of small disconnected islands
    par=np.arange(len(v))
    def find(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for a,b,c in t:
        ra,rb,rc=find(a),find(b),find(c); par[rb]=ra; par[rc]=ra
    root=np.array([find(a) for a in t[:,0]]); u,cnt=np.unique(root,return_counts=True); big=u[cnt>=minf]
    return t[np.isin(root,big)]
def inside_report(v,t,label):
    # problem 3 measure: triangles (wholly above z 1.36) with a vertex, an edge midpoint or the centroid inside the head skin; and triangles that cut through the skin (an edge crosses it)
    tv=v[t]; sel=np.where(tv[:,:,2].min(1)>1.36)[0]; tv=tv[sel]
    pts=np.concatenate([tv[:,0],tv[:,1],tv[:,2],(tv[:,0]+tv[:,1])/2,(tv[:,1]+tv[:,2])/2,(tv[:,2]+tv[:,0])/2,tv.mean(1)]); _,_,dd=closest(TB,pts)
    ins=(dd.reshape(7,-1)<-0.0003).any(0); cross=np.zeros(len(tv),bool)
    for i in range(len(tv)):
        for a_,b_ in ((0,1),(1,2),(2,0)):
            e=tv[i,b_]-tv[i,a_]; L=float(np.linalg.norm(e))
            if L>1e-9 and TB.ray_cast(Vector(tv[i,a_]),Vector(e/L),L)[0] is not None: cross[i]=True; break
    say(f'{label}: hair tris (above z 1.36: head and face) with a sample point inside the head: {int(ins.sum())}; with an edge crossing the skin: {int(cross.sum())}')
    return sel[ins|cross]
inside_report(hv0,ht0,'BEFORE')
hv=hv0.copy(); ht=ht0.copy()
q0,n0,d0=closest(TS,hv0); s0,_=sfield(q0)
zone=sstep(PRM['zlo'],PRM['zhi'],q0[:,2])*(1-sstep(0.055,0.075,np.abs(d0)))   # forehead / temple band of the shell near the head
say('orig: verts inside head (d<0, z>1.36):',int(((closest(TB,hv0)[2]<0)&(hv0[:,2]>1.36)).sum()))
# ---- 1. pre-carve: geometry in front of / over the ear and cheek (sideburn lobes, spike locks): seen from the same-side profile it lies on the reference's face
def offenders(v,views,ero,side_only=True):
    off=np.zeros(len(v),bool)
    for vn in views:
        c=cam(vn); d=camdir(c); px=proj(c,v); m=eroded(vn,ero)
        f,ok=mask_at(m,px); cand=f&ok&(v[:,2]>1.37)
        if side_only: cand&=(v[:,0]*d[0]>0.02)
        for i in np.where(cand)[0]:
            if TB.ray_cast(Vector(v[i]+d*1e-3),Vector(d))[0] is None: off[i]=True
    return off
PROF=['head_profile_l','head_profile_r']
off=offenders(hv,PROF,PRM['ero'])&(zone<0.5)
kill=off[ht].any(1)
lobe=(zone<0.5)&(hv[:,1]<PRM['ycut'])&(hv[:,2]>1.36)&(hv[:,2]<1.53)   # sideburn lobes / spike locks in front of the ear, below the temple band
kill|=lobe[ht].all(1); ht=ht[~kill]; say('pre-carve (ear/cheek level: profile offenders + lobes in front of the ear): faces removed',int(kill.sum()))
ht=drop_small(hv,ht)
_b,_E=boundary(ht,len(hv)); d0s=lap_smooth(d0,adjacency(len(hv),_E),20)   # smoothed original stand-off
# ---- 2. hug + slide the forehead/temple rim onto the reference hairline
for it in range(int(PRM['iters'])):
    bnd,E=boundary(ht,len(hv)); adj=adjacency(len(hv),E)
    q,n,d=closest(TS,hv); s,g=sfield(q)
    rim=np.where(bnd&(zone>0.02))[0]
    r,near=dijkstra(hv,adj,rim,maxd=PRM['R']*1.2)
    D=np.zeros_like(hv); sr=np.clip(s[rim],-0.05,0.05)
    gt=g[rim]-n[rim]*(g[rim]*n[rim]).sum(1,keepdims=True); gt/=np.maximum(np.linalg.norm(gt,axis=1,keepdims=True),1e-9)
    D[rim]=-sr[:,None]*gt
    has=near>=0; fall=np.zeros(len(hv)); fall[has]=1-sstep(0,PRM['R'],r[has]); D[has]=D[near[has]]*fall[has,None]
    D=lap_smooth(D,adj,6)*zone[:,None]
    hv=hv+D*(0.7 if it<PRM['iters']-1 else 1.0)
    # hug: stand-off grows from d0 at the hairline to the original one S0 inside it
    q,n,d=closest(TS,hv); s,g=sfield(q)
    s=lap_smooth(s,adj,8); dn=PRM['d0']+(np.maximum(d0s,PRM['d0'])-PRM['d0'])*sstep(0,PRM['S0'],s)
    dn=d0+(dn-d0)*zone
    dirn=hv-q; ln=np.linalg.norm(dirn,axis=1,keepdims=True); dirn=np.where(ln>1e-6,dirn/np.maximum(ln,1e-9)*np.sign(d)[:,None],n)
    tgt=q+dirn*dn[:,None]
    mv=lap_smooth(tgt-hv,adj,3); hv=hv+mv
    say(f'iter {it}: rim verts {len(rim)}, rim |s| mean {np.abs(s[rim]).mean()*1000:.1f} mm max {np.abs(s[rim]).max()*1000:.1f} mm')
for k in range(int(PRM['relax'])):
    bnd,E=boundary(ht,len(hv)); adj=adjacency(len(hv),E)
    sm=lap_smooth(hv,adj,4,lock=bnd); hv=hv+(sm-hv)*zone[:,None]
    q,n,d=closest(TS,hv); s,g=sfield(q)
    s=lap_smooth(s,adj,8); dn=PRM['d0']+(np.maximum(d0s,PRM['d0'])-PRM['d0'])*sstep(0,PRM['S0'],s); dn=d+(dn-d)*zone
    dirn=hv-q; ln=np.linalg.norm(dirn,axis=1,keepdims=True); dirn=np.where(ln>1e-6,dirn/np.maximum(ln,1e-9)*np.sign(d)[:,None],n)
    hv=q+dirn*dn[:,None]
# ---- 3. carve what still lies over the reference face (all five views for the near-skin shell, profiles for everything on that side)
q,n,d=closest(TS,hv); s,g=sfield(q)
off=(offenders(hv,PROF,0)&(zone<0.5))|(offenders(hv,PROF,PRM['zero']+2)&(zone>=0.5))
off|=offenders(hv,['head_front','head_q34_l','head_q34_r'],PRM['ero']+2,side_only=False)&(np.abs(d)<0.02)&(hv[:,2]>1.45)
kill=(off[ht].sum(1)>=2)|((off&(zone<0.5))[ht].any(1)); ht=ht[~kill]; say('carve: faces removed',int(kill.sum())); ht=drop_small(hv,ht)
# ear fully visible: remove shell faces that sit in front of the model's own ear as seen from the side, the 3/4 and the front (with a margin)
TE=bvh(bv,bt[ear&head]); cand=np.where((hv[:,2]>1.39)&(hv[:,2]<1.52)&(np.abs(hv[:,0])>0.05)&np.isin(np.arange(len(hv)),ht))[0]; eo=np.zeros(len(hv),bool); m=PRM['ear_clear']
for vn in VIEWS[:5]:
    c=cam(vn); d=camdir(c); a1=np.cross(d,[0,0,1.0]); a1/=np.linalg.norm(a1); a2=np.cross(d,a1)
    for i in cand:
        if eo[i] or ('profile' in vn or 'q34' in vn) and hv[i,0]*d[0]<0: continue
        for o in ((0,0),(m,0),(-m,0),(0,m),(0,-m)):
            if TE.ray_cast(Vector(hv[i]+a1*o[0]+a2*o[1]),Vector(-d),0.1)[0] is not None: eo[i]=True; break
kill=eo[ht].any(1); ht=ht[~kill]; say('ear clearance: faces removed',int(kill.sum())); ht=drop_small(hv,ht)
def teeth(ht):   # saw teeth of the cut: faces with two or more open edges
    for _ in range(6):
        E,c=edges_of(ht); be=set(map(tuple,E[c==1])); nb=np.zeros(len(ht),int)
        for k in ((0,1),(1,2),(2,0)):
            e=np.sort(ht[:,k],1); nb+=np.array([tuple(x) in be for x in e])
        t3=(nb>=2)&(hv[ht][:,:,2].min(1)>1.37); ht=ht[~t3]
    return ht
ht=teeth(ht)
ht=drop_small(hv,ht)
# ---- 4. nothing inside the head: push shell verts that are inside the skin (or closer than 2 mm) out to 2.5 mm
for _ in range(3):
    qb,nb,db=closest(TB,hv); bad=(db<0.002)&(hv[:,2]>1.33)&np.isin(np.arange(len(hv)),ht)
    hv[bad]=qb[bad]+nb[bad]*0.0025
say('after: used verts inside head:',int(((closest(TB,hv)[2]<0)&np.isin(np.arange(len(hv)),ht)&(hv[:,2]>1.33)).sum()))
# ---- 5. smooth the trimmed edge (only boundary verts near the head that moved or were cut)
bnd,E=boundary(ht,len(hv)); adj=adjacency(len(hv),E); b0,_=boundary(ht0,len(hv0))
newb=bnd&(hv[:,2]>1.37)&(~b0|(zone>0.02))
badj=[[] for _ in range(len(hv))]; _,c=edges_of(ht)
for a,b in E[c==1]: badj[a].append(b); badj[b].append(a)
for _ in range(int(PRM['bsm'])):
    nw=hv.copy()
    for i in np.where(newb)[0]:
        if len(badj[i])==2: nw[i]=0.5*hv[i]+0.25*(hv[badj[i][0]]+hv[badj[i][1]])
    hv=nw
qb,nb,db=closest(TB,hv); bad=(db<0.002)&(hv[:,2]>1.33)&np.isin(np.arange(len(hv)),ht); hv[bad]=qb[bad]+nb[bad]*0.0025
bad_t=inside_report(hv,ht,'after push-out')
if len(bad_t):   # what still pokes in after the push-out is junk at the cut: remove
    keepm=np.ones(len(ht),bool); keepm[bad_t]=False; ht=ht[keepm]; ht=drop_small(hv,ht); inside_report(hv,ht,'AFTER')
say('out tris',len(ht),f'({len(ht)/len(ht0)*100-100:+.1f} %)','max vertex move mm',float(np.linalg.norm(hv-hv0,axis=1).max()*1000))
np.savez(f'{H}/out/{TAG}.npz',hv=hv,ht=ht,bv=bv,bt=bt,zone=zone)
json.dump(dict(prm=PRM,log=log),open(f'{H}/out/{TAG}_log.json','w'),indent=1)
# ---- write back into the mesh: move verts, delete removed faces (keeps UVs, Flow colours, weights of the surviving verts)
me=ho.data
# shading normals: the mesh carries custom normals; keep them where nothing moved, rebuild (smoothed geometric) where the shell was reshaped
def vnorm(v,t):
    n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); vn=np.zeros_like(v)
    for i in range(3): np.add.at(vn,t[:,i],n)
    return vn/np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
cn=np.zeros(len(me.loops)*3); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3)
lv=np.zeros(len(me.loops),dtype=np.int32); me.loops.foreach_get('vertex_index',lv)
on=np.zeros_like(hv0); np.add.at(on,lv,cn); on/=np.maximum(np.linalg.norm(on,axis=1,keepdims=True),1e-12)
g0=vnorm(hv0,ht0); sgn=1.0 if (on*g0).sum(1).mean()>0 else -1.0
_b,_E=boundary(ht,len(hv)); gn=lap_smooth(vnorm(hv,ht)*sgn,adjacency(len(hv),_E),int(PRM['nsm']))
mvd=np.linalg.norm(hv-hv0,axis=1); _bn=np.zeros(len(hv),bool); _bn[_b]=True
w=np.maximum(sstep(0.0005,0.004,mvd),lap_smooth((_bn&~b0).astype(float),adjacency(len(hv),_E),3)>0.02)[:,None]
nn=on*(1-w)+gn*w; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12)
say('normals: custom normals kept on',int((w[:,0]<0.01).sum()),'verts, rebuilt on',int((w[:,0]>0.99).sum()),'orig/geometric agreement sign',sgn)
me.vertices.foreach_set('co',hv.reshape(-1)); me.update()
me.normals_split_custom_set_from_vertices([Vector(x) for x in nn]); me.update()
keep=set(tuple(sorted(int(i) for i in t)) for t in ht)
bm=bmesh.new(); bm.from_mesh(me)
dead=[f for f in bm.faces if tuple(sorted(v.index for v in f.verts)) not in keep]
bmesh.ops.delete(bm,geom=dead,context='FACES'); bm.to_mesh(me); bm.free(); me.update()
say('mesh now: verts',len(me.vertices),'faces',len(me.polygons))
if PRM['glb']:
    for o in bpy.data.objects: o.select_set(o.type in ('MESH','ARMATURE'))
    bpy.ops.export_scene.gltf(filepath=f'{H}/out/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
# hair-only blend
for o in list(bpy.data.objects):
    if o.name!='JadeHair': bpy.data.objects.remove(o)
ho.parent=None
for m in list(ho.modifiers): ho.modifiers.remove(m)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{H}/out/{TAG}_hair.blend',copy=True)
say('saved')
