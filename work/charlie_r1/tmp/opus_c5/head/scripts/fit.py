import sys,json;sys.path.insert(0,'scripts');sys.path.insert(0,'.')
from hlib import *
from deform import *
from targets import targets
b=GLB('build/ac4z.glb');P0=parts(b);cv0=P0[('cap',0)][0]
T=[targets(i) for i in range(4)]
def build(p):
    P={}
    for k,(V,F) in P0.items():
        if k[0]=='cap':P[k]=(apply_cap(V,p),F)
        elif k[0] in('fringe','CharlieRightCurlEnds'):P[k]=(apply_hair(V,p,cv0),F)
        else:P[k]=(V,F)
    return P
def score(P,verbose=False):
    out={}
    for i in range(4):
        cap_t,out_t,hair_t,col=T[i]
        s=sil(P,i);s[col:]=0;c=sil(P,i,('cap',));c[col:]=0
        out[i]=(float((s&out_t).sum()/(s|out_t).sum()),float((c&cap_t).sum()/(c|cap_t).sum()))
    return out
def obj(p):
    s=score(build(p));return -(s[0][0]+s[1][0]+2*s[2][0]+1.5*s[3][0]+0.5*(s[2][1]+s[3][1]+s[1][1]))
if __name__=='__main__':
    p=dict(DEF);print('base',score(build(p)),obj(p))
C0=np.array([0,1.50,0.0])
def bins(V,na=48,ne=16):
    d=V-C0;r=np.linalg.norm(d,axis=1);az=np.arctan2(d[:,0],d[:,2]);el=np.arcsin(np.clip(d[:,1]/r,-1,1))
    ka=((az+np.pi)/(2*np.pi)*na).astype(int)%na;ke=np.clip((el/(np.pi/2)*ne).astype(int),-1,ne-1)
    return ka,ke,r
SK=P0[('Body',0)][0];SK=SK[SK[:,1]>1.50]
def clearance(P):
    cv=P[('cap',0)][0];ka,ke,r=bins(cv);inner=np.full((48,17),9.)
    for a,e,rr in zip(ka,ke+1,r):inner[a,e]=min(inner[a,e],rr)
    sa,se,sr=bins(SK);m=inner[sa,se+1]<9
    return float((sr[m]-inner[sa[m],se[m]+1]).max())  # >0 = skull pokes out of cap inner shell
def obj2(p):
    P=build(p);s=score(P);pen=max(0,clearance(P)+0.003)*200
    return -(s[0][0]+s[1][0]+2*s[2][0]+1.5*s[3][0]+0.5*s[3][1])+pen
