# r5 fc probe: dihedral folds + x=0 section of Body basis (glTF y-up, z fwd) in nose/lip/chin zones
import numpy as np, sys
d=np.load(sys.argv[1],allow_pickle=True); V=d['Body/V'].astype(float); T=d['Body/tri']
tm=d['Body/tri_mat']; print('mats',d['Body/mats'], np.bincount(tm))
fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fa=np.linalg.norm(fn,axis=1); fn/=np.maximum(fa[:,None],1e-12)
E={}
for t,tr in enumerate(T):
    for a,b in ((0,1),(1,2),(2,0)):
        k=(min(tr[a],tr[b]),max(tr[a],tr[b])); E.setdefault(k,[]).append(t)
rows=[]
for (a,b),ts in E.items():
    if len(ts)!=2: continue
    m=(V[a]+V[b])/2
    if not (m[2]>0.04 and 1.33<m[1]<1.50 and abs(m[0])<0.05): continue
    ang=np.degrees(np.arccos(np.clip(fn[ts[0]]@fn[ts[1]],-1,1)))
    rows.append((ang,a,b,*m,np.linalg.norm(V[a]-V[b])*1000))
rows=np.array(rows); print('edges in zone',len(rows))
for zone,cond in (('mid nose/lip |x|<12mm y1.39-1.47',(np.abs(rows[:,3])<0.012)&(rows[:,4]>1.39)&(rows[:,4]<1.47)),('chin y1.33-1.39 |x|<45mm',(rows[:,4]<1.39))):
    r=rows[cond]; r=r[np.argsort(-r[:,0])]
    print(zone,'n',len(r),'angle p50 %.1f p90 %.1f'%(np.median(r[:,0]),np.percentile(r[:,0],90)), 'n>20deg',(r[:,0]>20).sum(),'n>35',(r[:,0]>35).sum())
    for x in r[:25]: print('  %.0f deg v%d-%d at x%.1f y%.1f z%.1f mm len %.1f'%(x[0],x[1],x[2],x[3]*1000,x[4]*1000,x[5]*1000,x[6]))
# x=0 section
segs=[]
for t in T:
    s=V[t,0]; pts=[]
    for a,b in ((0,1),(1,2),(2,0)):
        if (s[a]>0)!=(s[b]>0): u=s[a]/(s[a]-s[b]); pts.append(V[t[a]]+u*(V[t[b]]-V[t[a]]))
    if len(pts)==2: segs.append(pts)
segs=np.array(segs); np.save(sys.argv[2],segs); print('section segs',len(segs))
