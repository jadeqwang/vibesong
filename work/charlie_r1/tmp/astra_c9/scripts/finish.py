"""Transfer oc7's cloth shading on the corrected chest and keep its silhouette."""
from stance import *
from male.xcc_glb import GLB as Binary
import shutil
def finish(src,dst):
    old=Binary(GLB);b=Binary(HERE/f'build/{src}.glb')
    pr=next(m for m in b.J['meshes'] if m['name']=='suit04_tee')['primitives'][0]
    p=pr['attributes']['POSITION'];n=pr['attributes']['NORMAL']
    v=old.get(p);base=old.get(n);current=b.get(n)
    # Use the original custom cloth normals across the sculpt band. The old knit weave
    # and folds are stable across the profile-depth correction's narrow upper falloff.
    keep=(v[:,1]>1.065)&(v[:,1]<1.205)&(abs(v[:,0])<.16)
    prev=current.copy();current[keep]=base[keep];b.put(n,current)
    print('chest normals restored',np.any(current!=prev,1).sum())
    b.save(HERE/f'build/{dst}.glb')
    for s in ('views','turn'):shutil.copyfile(HERE/f'build/{src}_{s}.json',HERE/f'build/{dst}_{s}.json')
if __name__=='__main__':finish(*sys.argv[1:])
