# r4/tops.py RENDERDIR [RENDERDIR2..] : hair top height (drawing vs render, mm; + = render taller), nape bottom behind the ear in profiles (mm, + = render longer), back nape bottom
import sys, cv2; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
from refmask import hairm
def top(m):
    r=np.nonzero(m[:700].any(1))[0]; return r.min()
def nape(h,v):
    # lowest hair pixel in the back half of the head (profile: behind the ear column), rows < 800, largest component only
    cols=np.nonzero(h[:650].any(0))[0]; 
    if 'profile_l' in v: x0=int(np.percentile(cols,70)); sub=h[:, x0:]
    elif 'profile_r' in v: x1=int(np.percentile(cols,30)); sub=h[:, :x1]
    else: sub=h
    r=np.nonzero(sub[:820].sum(1)>3)[0]; return r.max()
for D in sys.argv[1:]:
    out=[]
    for v in ['head_front','head_q34_l','head_q34_r','head_profile_l','head_profile_r','head_q34_high','head_q34_low','head_high_front','head_back']:
        b=cv2.imread(f'{D}/{v}.png')
        if b is None: continue
        a=cv2.imread(f'{R2}/{v}.png'); mm=SH[v]['ortho']*1000/1024
        A=~masks(a)['bg']; B=~masks(b)['bg']; ha=hairm(a); hb=hairm(b)
        s=f'{v[5:]}: top {(top(A)-top(B))*mm:+.0f}'
        if 'profile' in v or 'back' in v: s+=f' nape {(nape(hb,v)-nape(ha,v))*mm:+.0f}'
        out.append(s)
    print(D.split('/')[-1],' | '.join(out))
