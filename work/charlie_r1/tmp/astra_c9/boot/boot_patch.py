import numpy as np
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def shape(v,name,p):
    x,y,z=v.T
    side=np.where(x>0,1,-1)
    heel=1-smooth((z+.06)/.13)
    toe=smooth((z-.035)/.13)
    out=v.copy()
    if name=='boots_work':
        medial=1-smooth((abs(x)-.07)/.09)
        out[:,0]+=side*(p[0]*heel*medial+p[1]*toe)*.001
        out[:,2]+=p[2]*heel*.001
        out[:,1]+=p[5]*smooth(y/.050)*toe*.001
    else:
        cuff=1-smooth((y-.112)/.10)
        out[:,1]-=(p[3]*heel+p[4]*(1-heel))*cuff*.001
    return out

def apply_boot(b,parameters=None):
    """Reshape the planted ac9 boots and jeans cuffs in bind space. Dimensions are metres."""
    if parameters is None:
        parameters=FIT_PARAMETERS
    seen=set()
    report={}
    for mesh in b.J['meshes']:
        name=mesh.get('name')
        if name not in ('boots_work','suit04_jeans'):
            continue
        for primitive in mesh['primitives']:
            attributes=primitive['attributes']
            pos=attributes['POSITION']
            if pos in seen:
                continue
            seen.add(pos)
            v=b.get(pos).astype(float)
            out=shape(v,name,parameters)
            changed=np.any(v!=out,axis=1)
            if 'NORMAL' in attributes and changed.any():
                pts=v[changed]
                eps=1e-5
                jac=np.stack([(shape(pts+e,name,parameters)-shape(pts-e,name,parameters))/(2*eps)
                              for e in eps*np.eye(3)],axis=2)
                normal_id=attributes['NORMAL']
                nr=b.get(normal_id)
                normals=np.linalg.solve(jac.transpose(0,2,1),nr[changed,:,None])[:,:,0]
                nr[changed]=normals/np.linalg.norm(normals,axis=1,keepdims=True)
                b.put(normal_id,nr)
            b.put(pos,out)
            report[name]=dict(vertices=int(changed.sum()),max_delta_mm=float(np.linalg.norm(out-v,axis=1).max()*1000))
    return report

# Millimetres for medial heel narrowing, toe flare, heel shortening, posterior
# cuff drop, anterior cuff drop, and toe lift. Sole elevations are preserved.
FIT_PARAMETERS=(9.56,2.58,1.86,1.93,-1.69,0.0)
