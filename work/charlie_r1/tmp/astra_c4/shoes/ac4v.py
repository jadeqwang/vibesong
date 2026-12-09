"""Let the front of the denim hem break over the instep, with the top of the tongue under the cuff."""
from shoe_fit import *
from scipy.optimize import differential_evolution

class Cuff:
    def __init__(self):
        self.models=[]
        for path,ss in [(BASE,shots),(HERE.parent/'build/ac4y.glb',json.loads((HERE.parent/'build/ac4y_views.json').read_text())[:4])]:
            d=glbpose.load(str(path),meshes=['boots_work','suit04_jeans'])
            r=glbpose.bone_mats(d,json.loads((OPUS/'build/ac_body4_shots.json').read_text())[0]['pose'])
            parts=[]
            for name in ['boots_work','suit04_jeans']:
                p=d['meshes'][name][0]
                m=mix(p,r);q=apply(p['V'],m);parts.append((p,m,np.linalg.inv(m),q))
            views=[]
            for i,s in enumerate(ss):
                w,h=s['res'];ex,ey=cam_axes(s['yaw'],s['pitch'],s['roll'])
                proj=np.stack([ex*h/s['ortho'],-ey*h/s['ortho'],np.cross(ex,ey)],1);o=np.array([(w-1)/2,(h-1)/2-828,0])-np.asarray(s['target'])@proj
                rig=glbpose.bone_mats(d,s['pose']);a,b=crops[i]
                views.append(([mix(p,rig) for p,m,n,q in parts],proj,o,ref_class[828:966,a:b]==4))
            self.models.append((parts,views))
    @staticmethod
    def deform(parts,params):
        drop,spread,flank,back,tuck,lower=params
        output=[]
        for i,(p,m,inv,q) in enumerate(parts):
            y=q[:,1];x=abs(q[:,0]);z=q[:,2];side=np.sign(q[:,0])
            v=q.copy()
            if i==1:
                hem=1-smooth(.109,.205,y)
                front=smooth(-.052,.041,z)
                # Wrap the whole front half with the side seams lifting gradually toward the heel.
                v[:,1]-=.001*hem*(drop*front+back*(1-front))
                v[:,2]+=.001*spread*front*hem
                v[:,0]+=.001*flank*side*np.clip((x-.124)/.056,-1,1)*front*hem
            else:
                # The laces and tongue are on the same boot mesh; tuck them as a unit.
                tongue=smooth(.066,.117,y)*smooth(-.005,.05,z)
                v[:,2]-=.001*tuck*tongue
                v[:,1]-=.001*lower*tongue
            delta=v-q
            bind=p['V'].copy()
            moved=np.any(delta!=0,axis=1)
            bind[moved]=apply(v[moved],inv[moved])
            output.append(bind)
        return output
    def evaluate(self,params,verbose=False):
        scores=[];stats=[]
        for j,(parts,views) in enumerate(self.models):
            verts=self.deform(parts,params)
            rr=[]
            for i,(m,pr,o,target) in enumerate(views):
                dep=[raster(apply(v,mt)@pr+o,p[0]['F'],*target.shape) for v,p,mt in zip(verts,parts,m)]
                b,d=dep
                vis=(b>-1e8)&(b>=d)
                # Boot material in front of the trouser hem, in the upper shaft zone.
                cuff=(d>-1e8);dy=np.where(cuff,np.arange(len(cuff))[:,None],-1).max(0)
                # Restrict to points more than two pixels above the unobstructed hem to suppress edge AA.
                over=vis&cuff&(np.arange(len(cuff))[:,None]<dy-2)
                # Restrict to the upper boot (the far boot may overlap the near trouser in profile).
                over[np.arange(len(cuff))[:,None]+np.zeros((1,cuff.shape[1]))>82]=False
                met=Fit.metrics(vis,target)
                ratio=vis.sum()/target.sum()
                top=np.where(vis,np.arange(len(vis))[:,None],200).min(0);top0=np.where(target,np.arange(len(vis))[:,None],200).min(0)
                ix=(top<200)&(top0<200)
                upper=np.mean(np.clip(abs(top[ix]-top0[ix]),0,24))
                rr.append((round(ratio,3),int(over.sum()),round(upper,2),round(met[0],3)))
                # Give the merged stance a separate target. Keep other views close to reference scale.
                scores.append(([1.45,1.2,.8,.85][i])*(1.25 if j else .80)*(24*(1-met[0])+20*abs(ratio-1.025)+.55*upper+.010*over.sum()))
            stats.append(rr)
        return stats if verbose else np.mean(scores)+.012*np.sum(abs(params))
    @classmethod
    def build(cls,params,src,dst):
        # All changes use the source's own meshes/positions. Lower-body modifications are retained.
        d=glbpose.load(str(src),meshes=['boots_work','suit04_jeans'])
        s=glbpose.bone_mats(d,json.loads((OPUS/'build/ac_body4_shots.json').read_text())[0]['pose'])
        parts=[]
        for name in ['boots_work','suit04_jeans']:
            p=d['meshes'][name][0];m=mix(p,s);parts.append((p,m,np.linalg.inv(m),apply(p['V'],m)))
        vv=cls.deform(parts,params)
        glb=GLB(str(src))
        for name,(p,m,inv,q),new in zip(['boots_work','suit04_jeans'],parts,vv):
            a=next(x for x in glb.J['meshes'] if x['name']==name)['primitives'][0]['attributes']
            old=glb.get(a['POSITION']);oldn=glb.get(a['NORMAL']);move=np.any(new.astype('f')!=old,axis=1);nn=oldn.copy()
            delta=norm(new,p['F'])-norm(old,p['F'])
            n=oldn+delta;n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
            nn[move]=n[move]
            glb.put(a['POSITION'],new);glb.put(a['NORMAL'],nn)
        glb.save(str(dst))

if __name__=='__main__':
    if len(sys.argv)>1:
        Cuff.build(json.loads((HERE/'ac4v_last.json').read_text()),sys.argv[1],sys.argv[2])
    else:
        c=Cuff()
        p=np.array([14.,16.,1.,2.,7.,7.])
        lo=np.array([7,5,0,-1,0,0]);hi=np.array([27,31,9,6,14,14])
        print('baseline',c.evaluate(np.zeros(6),True),flush=True)
        for step in [5.,2.5,1.2]:
            now=c.evaluate(p)
            for k in [0,1,2,4,5,3]*2:
                win=p.copy()
                for d in [-2,-1,1,2]:
                    trial=p.copy();trial[k]+=d*step
                    if trial[k]<lo[k] or trial[k]>hi[k]:continue
                    cost=c.evaluate(trial)
                    if cost<now:now=cost;win=trial
                p=win
            print(step,p,c.evaluate(p,True),flush=True)
        (HERE/'ac4v_last.json').write_text(json.dumps(p.tolist()))
        c.build(p,BASE,HERE/'build/ac4v.glb');c.build(p,HERE.parent/'build/ac4y.glb',HERE/'build/ac4yv.glb')
