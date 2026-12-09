"""om41: hands shorter (uniform scale about the wrist joint, mesh + finger joint rests + inverse binds)
and forearms thicker (radial scale about the forearm bone, tapered to cuff and wrist).
usage: handfix.py SRC DST hand_scale forearm_gain   e.g. 0.90 0.13"""
import sys,json,numpy as np
from ab_build import GLB,node_globals
def main(src,dst,s=.9,gain=.13,L=0.):
    g=GLB(src);sk=g.J['skins'][0];joints=sk['joints'];N=g.J['nodes'];name={i:N[j]['name'] for i,j in enumerate(joints)}
    Gm=node_globals(g.J);pos={i:Gm[j][:3,3] for i,j in enumerate(joints)}
    log={}
    for side in ('Left','Right'):
        hand=[i for i,n in name.items() if n.startswith(side+'Hand') and n!=side+'Hand'];H=[k for k,n in name.items() if n==side+'Hand'][0]
        FA=[k for k,n in name.items() if n==side+'ForeArm'][0];W=pos[H];E=pos[FA];ax=(W-E)/np.linalg.norm(W-E);Lfa=np.linalg.norm(W-E)
        handset=set(hand+[H]);moved=0
        for m in g.J['meshes']:
            for p in m['primitives']:
                a=p['attributes']
                if 'JOINTS_0' not in a:continue
                J=g.get(a['JOINTS_0']);Wt=g.get(a['WEIGHTS_0']).astype(float);P=g.get(a['POSITION']).astype(float)
                wh=(Wt*np.isin(J,list(handset))).sum(1);wf=(Wt*(J==FA)).sum(1)
                if wh.max()==0 and wf.max()==0:continue
                # hand: scale about the wrist joint
                Pn=P+(wh*(s-1))[:,None]*(P-W)
                # forearm: radial thickening, tapered along the bone
                t=((P-E)@ax)/Lfa;bump=np.clip((t-.12)/.25,0,1)*np.clip((1.02-t)/.30,0,1);bump=bump*bump*(3-2*bump)
                r=(P-E)-np.outer((P-E)@ax,ax)
                Pn=Pn+((wf+wh*0)*gain*bump)[:,None]*r
                # forearm lengthening: stretch along the bone, hand chain translated by the full amount
                st=np.clip(t,0,1)*wf+wh;Pn=Pn+(st*L*Lfa)[:,None]*ax[None]
                ch=np.linalg.norm(Pn-P,axis=1)>1e-6
                if ch.any():
                    g.put(a['POSITION'],Pn.astype(np.float32));moved+=int(ch.sum())
        # joints: finger chain rests scale about the wrist (child translations of the hand chain)
        ndH=N[joints[H]];ndH['translation']=(np.array(ndH['translation'])*(1+L)).tolist()
        for i in hand:
            nd=N[joints[i]];nd['translation']=(np.array(nd['translation'])*s).tolist()
        log[side]=dict(moved_vertices=moved,hand_joints=len(hand))
    # inverse bind matrices for changed joints
    Gm2=node_globals(g.J);ibm=g.get(sk['inverseBindMatrices']).copy()
    for i,j in enumerate(joints):
        if name[i].startswith(('LeftHand','RightHand')):
            ibm[i]=np.linalg.inv(Gm2[j]).T.reshape(16) if ibm.ndim==2 else np.linalg.inv(Gm2[j]).T
    g.put(sk['inverseBindMatrices'],ibm.astype(np.float32));g.save(dst);print(json.dumps(log))
if __name__=='__main__':main(sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]))
