"""Reseat selected rear ringlet clusters, or test a rigid cap tilt about the front brim."""
import sys
import numpy as np
from scipy.spatial.transform import Rotation
from male.xcc_glb import GLB
from deform import ss


def update(glb, primitive, sculpt):
    attrs = primitive['attributes']
    v = glb.get(attrs['POSITION']).astype(float)
    n = glb.get(attrs['NORMAL']).astype(float)
    w = sculpt(v)
    j = np.stack([(sculpt(v + dv) - sculpt(v - dv)) / .00002 for dv in .00001*np.eye(3)], axis=-1)
    changed = np.any(v != w, axis=1)
    n[changed] = np.linalg.solve(j[changed].transpose(0,2,1), n[changed,:,None])[:,:,0]
    n[changed] /= np.linalg.norm(n[changed], axis=1, keepdims=True)
    glb.put(attrs['POSITION'], w)
    glb.put(attrs['NORMAL'], n)
    return int(changed.sum())


def groom(v):
    # Three rows of individual hooked locks. Top of each clump stays rooted.
    # Move the tips inward at the sides, with longer, staggered tips in the centre.
    x,y,z = v.T
    out = v.copy()
    for row,(root,rad,depth) in enumerate([(1.527,.052,.028),(1.478,.057,.033),(1.439,.055,.030)]):
        for k in range(-3,4):
            cx = k*.035 + (.008 if row==1 else 0)
            level = root + .003*np.cos(k*2 + row)
            tip = (level-y)/rad
            u = np.clip(tip,0,1)
            w = ss(0,.40,tip)*(1-ss(.92,1.3,tip))
            w *= np.exp(-((x-cx-.004*np.sin(u*np.pi))/ .027)**2 * 1.25)
            w *= ss(.042,.067,-z)
            w *= ss(.046,.065,-z + .12*abs(x))
            dx = -.017*(cx/.11) + .004*np.sin(u*np.pi*1.4+k)
            dy = -.005*(1-abs(k)/3) + .002*np.cos(k*2.6+row) + .004*abs(k)/3
            dz = depth*.36*(abs(k)/3+.25)
            out += np.stack([dx*w,dy*w,dz*w],axis=1)
    return out


def main(tag):
    b = GLB('build/oc5u.glb')
    parts = {m['name']:m['primitives'] for m in b.J['meshes']}
    cap=parts['cap'][0]
    if tag=='ac60':
        print('rear ringlet vertices sculpted', update(b,parts['fringe'][0],groom))
    elif tag=='ac61':
        pivot = np.array([0,1.525,.142])
        rot = Rotation.from_euler('x',-7,degrees=True).as_matrix()
        def tilt(v): return (v-pivot)@rot.T+pivot
        print('cap vertices rotated',update(b,cap,tilt))
        # Tuck displaced upper rear locks inside the new crown at its sides.
        def tuck(v):
            x,y,z=v.T
            w=ss(1.478,1.523,y)*ss(.028,.065,-z)
            delta=(tilt(v)-v)*w[:,None]
            delta[:,0]-=.045*x*w
            return v+delta
        print('tucked high rear vertices',update(b,parts['fringe'][0],tuck))
    b.save(f'build/{tag}.glb')
if __name__=='__main__':main(sys.argv[1])
