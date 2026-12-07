"""tmp/collab_ear/topo.py [TAG=p19e3 | path.glb] : junction audit of the JadeSkinPaint_Pinna primitive vs the other Body skin primitives.
Reports per side: boundary loops of the pinna, coincident skin verts, normal mismatch across the join, open gaps."""
import sys,json,struct,numpy as np
from scipy.spatial import cKDTree
R='/home/jade/Documents/vibesong/work/charlie_r1'
def load(path):
    raw=open(path,'rb').read(); jl=struct.unpack('<I',raw[12:16])[0]; j=json.loads(raw[20:20+jl]); o=20+jl
    bl=struct.unpack('<I',raw[o:o+4])[0]; return j,bytearray(raw[o+8:o+8+bl]),raw
CT={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(j,b,i):
    a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]; off=bv.get('byteOffset',0)+a.get('byteOffset',0); n=NC[a['type']]; dt=np.dtype(CT[a['componentType']])
    st=bv.get('byteStride') or dt.itemsize*n
    if st==dt.itemsize*n: return np.frombuffer(b,dt,a['count']*n,off).reshape(a['count'],n).copy()
    return np.stack([np.frombuffer(b,dt,n,off+k*st) for k in range(a['count'])])
def prims(j,mesh='Body'):
    m=next(m for m in j['meshes'] if m['name']==mesh); return {j['materials'][p['material']]['name']:p for p in m['primitives']}
def boundary(I):
    e=np.r_[I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]; es=np.sort(e,1); u,c=np.unique(es,axis=0,return_counts=True); return u[c==1]
if __name__=='__main__':
    t=sys.argv[1] if len(sys.argv)>1 else 'p19e3'; path=t if t.endswith('.glb') else f'{R}/build/{t}.glb'
    j,b,_=load(path); PR=prims(j)
    G={}
    for n,p in PR.items():
        G[n]=dict(P=acc(j,b,p['attributes']['POSITION']),N=acc(j,b,p['attributes']['NORMAL']),I=acc(j,b,p['indices']).reshape(-1,3).astype(int),UV=acc(j,b,p['attributes']['TEXCOORD_0']))
        print(n,len(G[n]['P']),'tris',len(G[n]['I']),'bbox',G[n]['P'].min(0).round(3),G[n]['P'].max(0).round(3))
    pin=G['JadeSkinPaint_Pinna']; skinn=[n for n in G if n.startswith('JadeSkinPaint') and n!='JadeSkinPaint_Pinna']
    SP=np.vstack([G[n]['P'] for n in skinn]); SN=np.vstack([G[n]['N'] for n in skinn]); tree=cKDTree(SP)
    # weld pinna by position for topology
    u,inv=np.unique(pin['P'].round(6),axis=0,return_inverse=True); Iw=inv[pin['I']]
    be=boundary(Iw); bv=np.unique(be)
    for side,sg in (('R',-1),('L',1)):
        sel=bv[u[bv,0]*sg>0]; d,k=tree.query(u[sel])
        print(side,'pinna welded verts',int((u[:,0]*sg>0).sum()),'boundary verts',len(sel),'coincident(<0.05mm) with skin',int((d<5e-5).sum()),'gap mm: max %.2f mean %.2f'%(d.max()*1e3,d.mean()*1e3), 'n>0.3mm',int((d>3e-4).sum()))
        # normal mismatch at coincident boundary verts
        pt=cKDTree(pin['P']); 
        mism=[]
        for v,dd,kk in zip(sel,d,k):
            if dd>5e-5: continue
            pi=pt.query_ball_point(u[v],1e-5); si=tree.query_ball_point(u[v],1e-5)
            a=pin['N'][pi].mean(0); c=SN[si].mean(0); mism.append(np.degrees(np.arccos(np.clip(a@c/np.linalg.norm(a)/np.linalg.norm(c),-1,1))))
        mism=np.array(mism); print('   normal mismatch deg at join: mean %.1f p90 %.1f max %.1f, n>10deg %d'%(mism.mean(),np.percentile(mism,90),mism.max(),(mism>10).sum()))
        # internal pinna normal splits (same position, different normals)
        vs=np.nonzero(u[:,0]*sg>0)[0]; ns=0; mx=0
        grp={}
        for i,w in enumerate(inv): grp.setdefault(w,[]).append(i)
        for v in vs:
            g=grp[v]
            if len(g)>1:
                Nn=pin['N'][g]; a=np.degrees(np.arccos(np.clip(Nn@Nn.T,-1,1))).max()
                if a>10: ns+=1; mx=max(mx,a)
        print('   internal split verts with normal diff >10deg:',ns,'max %.0f'%mx)
