"""Fit ankle spacing while leaving the soles at their original height and direction."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from xmg_rig import Rig,Rot,q2eul,eul2q
import xmc_skel as xs

def fit(src,tag):
    r=Rig(src,meshes=());g=r.g
    doc=json.loads(Path('../astra_max2/build/am49_pose.json').read_text())
    p=doc['pose'];q0,x0=r.fk(p);joints=[]
    for side,sign in [('Right',-1),('Left',1)]:
        hip,knee,foot=[side+n for n in ['UpLeg','Leg','Foot']]
        # Front trouser center spacing at y=870 is 115.5 vs 193.5 px, at 553 px/m.
        goal=x0[foot]-[sign*.070,0,0]
        orig=np.array(p[hip]+[p[knee][0]])
        def apply(v):
            p[hip]=v[:3].tolist();p[knee][0]=v[3];return r.fk(p)
        def residual(v):
            return np.r_[(apply(v)[1][foot]-goal)*1000,(v-orig)*.015]
        res=least_squares(residual,orig,xtol=1e-11)
        q,x=apply(res.x);p[foot]=q2eul(q[r.parent[foot]].inv()*q0[foot])
        print(side,'ankle residual mm',np.round(1000*(x[foot]-goal),3))
        joints.extend((hip,knee,foot))
    G=xs.node_globals(g.J)
    clip=next(a for a in g.J['animations'] if a['name']=='Max Guitar Hold')
    for ch in clip['channels']:
        i=ch['target']['node'];node=g.J['nodes'][i];name=node['name']
        if name not in joints or ch['target']['path']!='rotation':continue
        world=Rot.from_matrix(G[i][:3,:3]);local=Rot.from_quat(node.get('rotation',[0,0,0,1]))
        q=(local*world.inv()*eul2q(p[name])*world).as_quat()
        g.put(clip['samplers'][ch['sampler']]['output'],np.array([q,q]))
    g.save('build/'+tag+'.glb');Path(f'build/{tag}_pose.json').write_text(json.dumps(doc,indent=1))
    for mode in ['match','eyes','detail','gaze_hold']:
        shots=json.loads(Path(f'../astra_max2/audit/am49_{mode}.json').read_text())
        for s in shots:
            for n in joints:s['pose'][n]=p[n]
        Path(f'audit/{tag}_{mode}.json').write_text(json.dumps(shots))
if __name__=='__main__':fit(*sys.argv[1:])
