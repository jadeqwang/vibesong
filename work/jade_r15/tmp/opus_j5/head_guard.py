"""Test every changed pixel against independent collar/garment geometry in each head camera."""
import os,sys,cv2,numpy as np,json
sys.path.insert(0,'tools')
from jbglb import GLB,xs
tag=sys.argv[1]; base=GLB('../collab_body/build/xjb03.glb');src=os.environ.get('CHECK_ROOT','.');new=GLB(src+'/build/'+tag+'.glb')
def surf(g,m):
    p=m['primitives'][0];return g.get(p['attributes']['POSITION']),g.get(p['indices']).reshape(-1,3)
protected=['Body','Eyes','JadeHair','Lash','TeethLib','TongueLib','JadeNeckTop']
meshes={m['name']:m for m in new.J['meshes']}
def accessors(p):
    return [p['indices'],*p['attributes'].values(),*(a for morph in p.get('targets',[]) for a in morph.values())]
def accessor_equal(i,j):
    a=base.J['accessors'][i];b=new.J['accessors'][j]
    if a!=b:return False
    views=[a['bufferView']] if 'bufferView' in a else []
    if 'sparse' in a:
        views.extend(a['sparse'][k]['bufferView'] for k in ['indices','values'])
    for k in views:
        va=base.J['bufferViews'][k]; vb=new.J['bufferViews'][k]
        if va!=vb:return False
        o=va.get('byteOffset',0); e=o+va['byteLength']
        if base.bin[o:e]!=new.bin[o:e]:return False
    return True
checked={}
for k in protected:
    b=next(m for m in base.J['meshes'] if m['name']==k)
    n=meshes[k]
    checked[k]=all(accessor_equal(i,j) for bp,np_ in zip(b['primitives'],n['primitives']) for i,j in zip(accessors(bp),accessors(np_)))
assert all(checked.values())
# Use the candidate's joints that can influence the visible head, neck, eyes and hair.
bglob=xs.node_globals(base.J);nglob=xs.node_globals(new.J)
joints=new.J['skins'][0]['joints'];bi=base.get(base.J['skins'][0]['inverseBindMatrices']);ni=new.get(new.J['skins'][0]['inverseBindMatrices'])
protected_j=[(k,i) for k,i in enumerate(joints) if any(t in new.J['nodes'][i].get('name','') for t in ('Head','Neck','Eye','Hair'))]
assert all(np.array_equal(bglob[i],nglob[i]) and np.array_equal(bi[k],ni[k]) for k,i in protected_j)
# World-space stencil uses only geometry at or below the neckline plus fitted accessories.
parts=[]
for k,m in meshes.items():
    if k not in ['JadeBody','JadePants2','JadeTop2','JadeJacket2','JadeShoes2','JadeShoeSole','JadeJacketTrim','JadeHeadphones','JadeCargoWebbing']:continue
    V,F=surf(new,m)
    if k=='JadeBody': F=F[V[F][...,1].max(1)<=1.352]
    F=F[V[F][...,1].max(1)>1.00]
    parts.append((V,F))
out={}
for s in json.load(open('audit/head_shots.json')):
    name=s['name']
    if name=='zz_settle':continue
    a=cv2.imread('../collab_body/audit/proof/xjb03/'+name+'.png');b=cv2.imread(src+'/audit/proof/'+tag+'/'+name+'.png')
    diff=(a!=b).any(2)
    yaw,pitch,roll=np.radians([s['yaw'],s['pitch'],s['roll']]);r=np.array([np.cos(yaw),0,-np.sin(yaw)]);back=np.array([np.sin(yaw)*np.cos(pitch),np.sin(pitch),np.cos(yaw)*np.cos(pitch)])
    u=np.cross(back,r);rc=np.cos(roll)*r+np.sin(roll)*u;uc=-np.sin(roll)*r+np.cos(roll)*u
    mask=np.zeros(a.shape[:2],np.uint8)
    for V,F in parts:
        Q=V-s['target'];xy=np.stack([Q@rc,-Q@uc],1)*1024/s['ortho']+512
        polys=np.round(xy[F]).astype(np.int32)
        ok=(polys[:,:,1].min(1)<1024)&(polys[:,:,1].max(1)>=0)
        for poly in polys[ok]:cv2.fillConvexPoly(mask,poly,1)
    mask=cv2.dilate(mask,np.ones((3,3),np.uint8))
    ys=np.where(diff)[0];cover=np.where(mask)[0]
    out[name]=dict(first_changed_row=int(ys.min()) if len(ys) else None,first_projected_clothing_or_lower_body_row=int(cover.min()),different_px=int(diff.sum()),different_outside_stencil=int((diff&~mask.astype(bool)).sum()))
json.dump(dict(protected_meshes=checked,protected_joint_count=len(protected_j),shots=out),open('audit/'+tag+'_head_guard.json','w'),indent=1)
print(out)
