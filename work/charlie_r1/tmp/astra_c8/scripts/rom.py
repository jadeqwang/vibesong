"""Exact cap versus hair triangle contact pairs, after skinning and viewer morphs."""
import json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tmp/fcl'),str(ROOT.parent/'opus_c3')]
import fcl
import glbpose
from male.xcc_glb import GLB

def bvh(v,f):
    f=f[(f[:,0]!=f[:,1]) & (f[:,1]!=f[:,2]) & (f[:,0]!=f[:,2])]
    mesh=fcl.BVHModel()
    mesh.beginModel(len(v),len(f))
    mesh.addSubModel(v,f.astype(np.int32))
    mesh.endModel()
    return fcl.CollisionObject(mesh)

def audit(tag):
    path=ROOT/'build'/f'{tag}.glb'
    names=['CharlieCap','CharlieCurls','CharlieRightCurlEnds','CharlieNapeRinglets']
    d=glbpose.load(str(path),meshes=names)
    b=GLB(path)
    meshes={m['name']:m for m in b.J['meshes']}
    for name,prims in d['meshes'].items():
        mesh=meshes[{'CharlieCap':'cap','CharlieCurls':'fringe'}.get(name,name)]
        for p,source in zip(prims,mesh['primitives']):
            p['morphs']={k:b.get(t['POSITION']) for k,t in zip(mesh.get('extras',{}).get('targetNames',[]),source.get('targets',[])) if 'POSITION' in t}
    del b
    vs=json.load(open(ROOT/'ac_look.json'))['view_shapes']
    shots=json.load(open(ROOT.parent/'opus_c3/build/oc01_romshots.json'))[:8]
    shots+=json.load(open(ROOT/'build/oc5u_views.json'))[:4]
    shots+=json.load(open(ROOT.parent/'opus_c3/build/oc02_render.json'))+json.load(open(ROOT.parent/'opus_c3/build/oc02_render_expr.json'))
    shots+=[dict(name='head_turn_'+str(y),yaw=y,pose={'Head':[12 if y%60 else -16,y*.3,7]}) for y in range(-180,180,15)]
    for angle in (-15,15):
        for axis in range(3):
            e=[0,0,0];e[axis]=angle
            pose={j:e for j in d['jnames'] if j.startswith(('CurlTemple','CurlNape'))}
            for yaw in (-92,0,92,180):
                shots.append(dict(name=f'groom_{axis}_{angle}_yaw{yaw}',yaw=yaw,pose=pose))
    results={}
    for shot in shots:
        yaw=shot.get('yaw',0)
        if 'pos' in shot:
            delta=np.array(shot['pos'])-shot.get('target',[0,1.465,0])
            yaw=np.rad2deg(np.arctan2(delta[0],delta[2]))
        shapes=shot.get('shapes',{}).copy()
        for k,(mid,a,c) in vs.items():
            u=np.clip((abs((yaw-mid+180)%360-180)-a)/(c-a),0,1)
            shapes[k]=1-u*u*(3-2*u)
        ms=glbpose.bone_mats(d,shot.get('pose',{}))
        r={}
        for name in names:
            if name not in d['meshes']:continue
            for p in d['meshes'][name]:
                v=p['V'].copy()
                for k,off in p['morphs'].items():
                    if shapes.get(k,0): v+=shapes[k]*off
                m=np.einsum('nk,nkij->nij',p['W'],ms[p['J']])
                v=np.einsum('nij,nj->ni',m[:,:3,:3],v)+m[:,:3,3]
                if name=='CharlieCap':
                    cap=bvh(v,p['F'])
                    continue
                result=fcl.CollisionResult()
                count=fcl.collide(cap,bvh(v,p['F']),fcl.CollisionRequest(num_max_contacts=200000,enable_contact=True),result)
                r[p['mat']]=r.get(p['mat'],0)+count
        results[shot['name']]=r
    (ROOT/f'{tag}_rom.json').write_text(json.dumps(results,indent=1)+'\n')
    print('poses',len(results),'max',max(map(lambda r:sum(r.values()),results.values())),results['rest_T'])
if __name__=='__main__':audit(sys.argv[1])
