import sys,json,itertools;sys.path.insert(0,'scripts')
from hem import *
H=Hem();res=[]
base=[hem_meas(H.render(i,H.tee['V']),H.ref[i]) for i in range(4)]
print('base',base,flush=True)
for A,sig,B in itertools.product([6,8,10,12,14],[20,28,36,45],[0,2,4]):
    p=[A,sig,B,55,15];V=H.deform(p)
    m=[hem_meas(H.render(i,V),H.ref[i]) for i in range(4)]
    L=abs(m[0][0]-502)+max(0,m[1][0]-505)*3+abs(m[1][0]-502)*.5+abs(m[3][0]-501)+sum(x[1] for x in m)
    res.append((L,p,m));print(round(L,2),p,m,flush=True)
res.sort(key=lambda r:r[0]);json.dump(res[:10],open('fit/hem.json','w'),indent=1)
print('best',res[:5])
