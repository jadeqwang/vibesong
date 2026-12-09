import sys,json; sys.path.insert(0,'.'); from lib3d import *
from pencil_fit import OWN
P=json.load(open(ROOT+'/work/jade_bun/v5/pencils.json')); F=json.load(open(sys.argv[1]))
for v in VIEWS:
    c=cams.cam(v); s=[]
    for col in ('pink','blue'):
        cap=c.project(np.array(F[col]['cap']))[0][0]; t=P[v[5:]][OWN[v[5:]][col][0]][:2]; s.append(f"{col} cap ({cap[0]:.0f},{cap[1]:.0f}) v5 ({t[0]},{t[1]}) d={np.hypot(*(cap-t)):.0f}")
    print(v,' | '.join(s))
