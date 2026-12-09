"""Reweight the hem's front panel to drape over both thighs and apply the fitted ring heights."""
from fit import *

def make(src,dst,config):
    b=GLB(src)
    p=next(m for m in b.J['meshes'] if m['name']=='suit04_tee')['primitives'][0];a=p['attributes']
    v=b.get(a['POSITION']);j=b.get(a['JOINTS_0']);w=b.get(a['WEIGHTS_0']);f=b.get(p['indices']).reshape(-1,3)
    # Apply the independently fitted delta from oc02 even after a seat or sleeve edit.
    # Normal changes below are evaluated on the combined geometry.
    baseline=GLB(str(OP/'build/oc02.glb'))
    original=next(m for m in baseline.J['meshes'] if m['name']=='suit04_tee')['primitives'][0]
    anchor=baseline.get(original['attributes']['POSITION']);del baseline
    cfg=json.loads(Path(config).read_text());y=field(anchor,np.array(cfg['hem']),'hem')
    new=(v+y).astype(v.dtype);n=b.get(a['NORMAL'])
    dn=normals(new.astype(float),f)-normals(v.astype(float),f)
    u=np.linalg.norm(dn,axis=1)>1e-8;nn=n[u]+dn[u];n[u]=nn/np.maximum(1e-8,np.linalg.norm(nn,axis=1,keepdims=True))
    names=[b.J['nodes'][q]['name'] for q in b.J['skins'][0]['joints']]
    joints=np.array([names.index(k) for k in ['Hips','Spine','LeftUpLeg','RightUpLeg']],dtype=j.dtype)
    amount=cfg['leg_blend']*ease(.01,.095,anchor[:,2])*lower_hem(anchor)
    u=amount>1e-6;wj=w[u];jj=j[u];k=amount[u,None]
    weights=np.stack([(wj*(jj==bone)).sum(1) for bone in joints],axis=1)
    assert np.abs(weights.sum(1)-1).max()<.0001
    leg=np.clip(.5+anchor[u,0]/cfg.get('leg_width',.14),0,1);other=np.stack([np.zeros(len(leg)),np.zeros(len(leg)),leg,1-leg],1)
    mixed=weights*(1-k)+other*k
    j[u]=np.broadcast_to(joints,(u.sum(),4));w[u]=mixed/mixed.sum(1,keepdims=True)
    b.put(a['POSITION'],new);b.put(a['NORMAL'],n);b.put(a['JOINTS_0'],j);b.put(a['WEIGHTS_0'],w)
    b.save(dst)
if __name__=='__main__':make(*sys.argv[1:4])
