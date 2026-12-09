"""Emboss four shallow crimp rings into each original-size pencil ferrule."""
import numpy as np, json
import trimesh
from pathlib import Path

def add_crimps(data,pose):
    for name in ['pink','blue']:
        key=name+'/PencilFerrule'
        v=data[key+'/V']
        d=np.asarray(pose[name]['dir']);cap=np.asarray(pose[name]['cap'])
        ds=(v-cap)@d;lo,hi=ds.min(),ds.max()
        r=np.max(np.linalg.norm(v-cap-ds[:,None]*d,axis=1))
        a=np.cross(d,[0.,0.,1.]);a/=np.linalg.norm(a); b=np.cross(d,a)
        theta=np.arange(32)*2*np.pi/32
        radial=np.cos(theta)[:,None]*a+np.sin(theta)[:,None]*b
        positions=[0,.025,.070,.082,.108,.12,.17,.182,.207,.219,.75,.762,.788,.8,.86,.872,.898,.91,.975,1]
        radius=[.93,.985,.985,1,1,.970,.970,1,1,.985,.985,1,1,.970,.970,1,1,.985,.985,.93]
        points=np.vstack([cap+(lo+t*(hi-lo))*d+r*k*radial for t,k in zip(positions,radius)])
        bands={'bright':[],'base':[],'edge':[]}
        for i in range(len(positions)-1):
            # Alternating material rings remain readable in film and PBR viewers.
            mat='bright' if radius[i]==radius[i+1]==1 else ('edge' if radius[i]==radius[i+1]==.970 else 'base')
            for j in range(32):
                k=i*32+j;l=i*32+(j+1)%32
                bands[mat].extend([[k,l,k+32],[l,l+32,k+32]])
        for i in range(1,31):
            bands['base'].append([0,i+1,i]);k=32*(len(positions)-1);bands['base'].append([k,k+i,k+i+1])
        mesh=trimesh.Trimesh(points,np.vstack(list(bands.values())),process=False)
        oldrgba=data[key+'/rgba']; rgb={'base':.78,'bright':1.09,'edge':.40}
        for label,faces in bands.items():
            dest=key if label=='base' else key+'_'+label
            data[dest+'/V']=points;data[dest+'/F']=np.array(faces);data[dest+'/N']=mesh.vertex_normals
            data[dest+'/rgba']=np.r_[oldrgba[:3]*rgb[label],1.]
    return data
if __name__=='__main__':
    import sys
    np.savez('out/pencils.npz',**add_crimps(dict(np.load('out/pencils.npz')),json.loads(Path(sys.argv[1]).read_text())))
