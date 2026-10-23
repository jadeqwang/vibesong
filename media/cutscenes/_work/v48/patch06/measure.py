"""v48_patch06 A: per-frame arm geometry near the label: outer silhouette line (thin dark outline strokes, RANSAC), foreshortening of the drawn label."""
import cv2, numpy as np, json, sys
W="media/cutscenes/_work/v48/patch06/"
cap=cv2.VideoCapture("media/gen/v47_06b_cur2_up_f03cccba85.mp4"); F=[]
while True:
    ok,f=cap.read()
    if not ok: break
    F.append(f)
E=json.load(open(W+"track_ecc.json")); R_=json.load(open(W+"track_rot.json"))
P=np.array(E["P"]); k0=E["k0"]; psi0=E["psi0"]; X=np.array(R_["X"])
c0=X[k0,:2]; Q=np.float64([[X[k0,2],X[k0,3]],[X[k0,3],X[k0,4]]]); ev,V=np.linalg.eigh(Q); Mq0=V@np.diag(np.sqrt(ev))@V.T
c,s=np.cos(np.deg2rad(psi0)),np.sin(np.deg2rad(psi0)); G0=Mq0@np.float64([[c,-s],[s,c]])*1.25   # asset unit disc (ring outer edge ~ the drawn ring) -> px
out=[]
for k in range(len(F)):
    Wk=P[k].reshape(2,3); ck=Wk[:,:2]@c0+Wk[:,2]; G=Wk[:,:2]@G0
    r=float(np.sqrt(abs(np.linalg.det(G))))
    g=cv2.cvtColor(F[k],cv2.COLOR_BGR2GRAY); B=130; x0,y0=int(ck[0])-B,int(ck[1])-B; roi=g[y0:y0+2*B,x0:x0+2*B]
    dark=(roi<95).astype(np.uint8); thick=cv2.morphologyEx(dark,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); thick=cv2.dilate(thick,np.ones((5,5),np.uint8))
    thin=dark&(1-thick)
    yy,xx=np.mgrid[:2*B,:2*B]; d=np.hypot(xx-B,yy-B)
    # exclude the label (its disc grown 12%) and far stuff
    lab=np.zeros_like(dark); Gi=np.linalg.inv(G); pts=np.stack([xx-B,yy-B],-1)@Gi.T; lab=(np.hypot(pts[...,0],pts[...,1])<1.12).astype(np.uint8)
    cand=thin&(1-lab)&(d<110).astype(np.uint8)
    ys,xs=np.where(cand>0); pts=np.stack([xs-B,ys-B],1).astype(np.float64)
    best=None
    rng=np.random.default_rng(k)
    for it in range(600):
        if len(pts)<40: break
        i,j=rng.choice(len(pts),2,replace=False); p,q=pts[i],pts[j]; v=q-p; L=np.linalg.norm(v)
        if L<15: continue
        v/=L; nrm=np.array([-v[1],v[0]]); dist=abs((pts-p)@nrm); inl=dist<2.0
        # inliers must span along the line near the label
        proj=(pts[inl]-p)@v; span=np.ptp(proj) if inl.sum()>1 else 0
        dl=abs((-p)@nrm)                         # distance label centre -> line
        if dl< r*0.9 or dl>110: continue
        nn=nrm if (p@nrm)>0 else -nrm            # from the label towards the line
        if nn@np.array([0.7071,-0.7071])<0.3: continue   # the arm's OUTER silhouette is to the right / above (the body and hair are left)
        score=inl.sum()*(span>60)
        if best is None or score>best[0]: best=(score,p.copy(),v.copy(),dl,int(inl.sum()),span)
    if best is None or best[0]<35: out.append(None); continue
    _,p,v,dl,ni,span=best
    nrm=np.array([-v[1],v[0]]);
    if (p@nrm)<0: nrm=-nrm                       # n points from label centre to the outline
    a=v
    wn=np.linalg.norm(G.T@nrm); wa=np.linalg.norm(G.T@a); f=wn/wa
    out.append(dict(k=k,c=ck.tolist(),n=nrm.tolist(),a=a.tolist(),d_out=float(dl),wn=float(wn),wa=float(wa),f=float(f),inl=ni,span=float(span)))
json.dump(out,open(W+"geom.json","w"))
for o in out[::3]:
    print(None if o is None else f"k{o['k']:2d} d_out {o['d_out']:5.1f} f {o['f']:.2f} wn {o['wn']:.1f} wa {o['wa']:.1f} n ({o['n'][0]:+.2f},{o['n'][1]:+.2f}) inl {o['inl']} span {o['span']:.0f}")
