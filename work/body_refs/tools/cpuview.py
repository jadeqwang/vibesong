# CPU close-up renderer of the Body mesh (painter's, per-tri texture at centroid or Lambert). Analysis only.
# usage: cpuview.py GLB OUT.jpg mode(tex|geo|both) yaw[,yaw..] cx cz half [mesh=Body]
import sys, numpy as np, cv2
sys.path.insert(0, __file__.rsplit('/',1)[0]); from glbload import GLB
def load(p, name='Body'):
    # merges all primitives; returns per-tri colours via texture or base colour factor
    g=GLB(p); m=[m for m in g.J['meshes'] if m.get('name')==name][0]; Ps=[];Fs=[];Cs=[];off=0
    for pi in range(len(m['primitives'])):
        b=g.mesh(name,pi); P=b['POSITION'].astype(float); F=b['F']+off; off+=len(P)
        mat=g.J['materials'][b['material']] if b['material'] is not None else {}; pbr=mat.get('pbrMetallicRoughness',{})
        if 'baseColorTexture' in pbr and 'TEXCOORD_0' in b:
            tex=cv2.imdecode(np.frombuffer(g.image(g.J['textures'][pbr['baseColorTexture']['index']]['source']),np.uint8),cv2.IMREAD_COLOR)
            uv=b['TEXCOORD_0'][b['F']].mean(1); h,w=tex.shape[:2]
            col=tex[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)].astype(float)
        else:
            f=pbr.get('baseColorFactor',[.8,.8,.8,1]); col=np.tile(np.array(f[2::-1][:3])*255,(len(F),1))
        Ps.append(P);Fs.append(F);Cs.append(col)
    return np.vstack(Ps),np.vstack(Fs),np.vstack(Cs),None
def render(P,F,UV,tex,yaw,cx,cz,half,S=800,mode='tex',sub=4):
    V=np.stack([P[:,0],-P[:,2],P[:,1]],1)   # x right, y depth(away from front cam = -z gltf), z up
    c,s=np.cos(np.radians(yaw)),np.sin(np.radians(yaw)); R=np.array([[c,-s,0],[s,c,0],[0,0,1]]); X=V@R.T
    t=X[F]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    img=np.full((S,S,3),200,np.uint8); sc=S/(2*half)
    L=np.array([0.35,-0.8,0.5]); L/=np.linalg.norm(L); sh=np.clip(np.abs(n@L),0,1)
    back=n[:,1]>0
    col=UV
    order=np.argsort(-t[:,:,1].mean(1))
    for k in order:
        p=np.stack([(t[k,:,0]-cx)*sc+S/2,(cz-t[k,:,2])*sc+S/2],1)
        if (p<-50).all() or (p>S+50).all(): continue
        if mode=='tex': cc=col[k]*(0.55+0.45*sh[k])
        else:
            v=60+180*sh[k]; cc=(v,v,v+10) if not back[k] else (60,60,200)   # backfaces red
        cv2.fillConvexPoly(img,np.round(p*16).astype(np.int32),tuple(float(x) for x in cc),lineType=cv2.LINE_AA,shift=4)
    return img
if __name__=='__main__':
    glb,out,mode,yaws,cx,cz,half=sys.argv[1:8]; name=sys.argv[8] if len(sys.argv)>8 else 'Body'
    P,F,UV,tex=load(glb,name); ims=[]
    for m in (['tex','geo'] if mode=='both' else [mode]):
        ims.append(np.hstack([render(P,F,UV,tex,float(y),float(cx),float(cz),float(half),mode=m) for y in yaws.split(',')]))
    cv2.imwrite(out,np.vstack(ims)); print(out)
