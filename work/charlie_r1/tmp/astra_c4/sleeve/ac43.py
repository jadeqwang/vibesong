"""Turn both sleeve openings inward and let the anterior cloth follow the upper arm.

Run from astra_c4 with its env.sh. Both edits use the garment's own bind space
and its original UVs. Positions and weights outside the two patches stay intact.
"""
import sys,tempfile
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from male.xcc_glb import GLB
from facing import sew

def articulate(src,out):
    b=GLB(src)
    tee=next(m for m in b.J['meshes'] if m['name']=='suit04_tee')
    a=tee['primitives'][0]['attributes']
    v=b.get(a['POSITION']);j=b.get(a['JOINTS_0']);w=b.get(a['WEIGHTS_0']);n=b.get(a['NORMAL'])
    x,y,z=v.T
    names=[b.J['nodes'][i]['name'] for i in b.J['skins'][0]['joints']]
    d2=((abs(x)-.174)/.045)**2+((y-1.222)/.050)**2+((z-.048)/.031)**2
    anterior=np.maximum(0,1-d2)**2
    crown=np.maximum(0,1-((abs(x)-.201)/.030)**2-((y-1.253)/.035)**2-((z+.005)/.032)**2)**2
    for sign,arm in ((1,'LeftArm'),(-1,'RightArm')):
        armid=names.index(arm)
        # Keep every original joint assignment. Transfer a smooth fraction of
        # shoulder/spine influence into the upper arm already bound here.
        idx,slot=np.where((j==armid)&((x*sign>0)&(anterior>0))[:,None])
        w[idx]*=1-anterior[idx,None]
        w[idx,slot]+=anterior[idx]
    v+=n*(.004*crown+.002*anterior)[:,None]
    b.put(a['POSITION'],v);b.put(a['WEIGHTS_0'],w);b.save(out)

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        shell=str(Path(tmp)/'sewn.glb')
        sew(sys.argv[1],shell)
        articulate(shell,sys.argv[2])
