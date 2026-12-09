"""Exact edge/triangle intersections for both meshes in the four delivered poses and the ROM set."""
from contact_cuff import *
from cuff_crossings import crossings
c=ContactCuff();params=json.loads((HERE/'contact_last.json').read_text());out={}
for (parts,views),base,new,path in zip(c.models,['oc02','ac4y'],['ac4v','ac4yv'],[BASE,HERE.parent/'build/ac4y.glb']):
    m=glbpose.load(str(path),meshes=['boots_work','suit04_jeans'])
    g=json.loads((OPUS/'build/oc01_romshots.json').read_text())[:8]
    extra=[]
    for sh in g:
        rig=glbpose.bone_mats(m,sh['pose'])
        extra.append(([mix(p,rig) for p,mt,inv,q in parts],None,None,None))
    for tag,vv in [(base,[p[0]['V'] for p in parts]),(new,c.deform(parts,params))]:
        row={}
        for label,view in zip(['front','q34','profile','back']+[s['name'] for s in g],views+extra):
            row[label]=[crossings(parts,vv,view)[1],crossings(parts,vv,view,reverse=True)[1]]
        out[tag]=row
for src,final in [(BASE,HERE/'build/ac4v_final.glb'),(HERE.parent/'build/ac4y.glb',HERE/'build/ac4yv_final.glb')]:
    a=GLB(str(src));b=GLB(str(final));diff=np.frombuffer(a.bin,'u1')!=np.frombuffer(b.bin,'u1');verify={}
    for name in ['boots_work','suit04_jeans']:
        me=next(m for m in a.J['meshes'] if m['name']==name);attrs=me['primitives'][0]['attributes']
        m=next(m for m in b.J['meshes'] if m['name']==name);assert m['primitives'][0]['attributes']==attrs
        for att in ['POSITION','NORMAL']:
            k=attrs[att];acc,off=a._loc(k);v=a.get(k);d=b.get(k);diff[off:off+v.nbytes]=False
            moved=np.where(np.any(v!=d,axis=1))[0]
            verify[name+'_'+att]=len(moved)
            if name=='boots_work' and att=='POSITION':verify['new_sole_vertices_moved']=int((moved>=7224).sum())
    verify['bytes_outside_four_accessors']=int(diff.sum());out[final.stem+'_binary']=verify
print(json.dumps(out,indent=1))
