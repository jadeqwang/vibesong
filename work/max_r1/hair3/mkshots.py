# mkshots.py : shots.json = 8 turnaround views + derived back view + 4x zoom regions (Blender-frame centres)
import sys; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
ZOOM=4
REG={'fringe':  {'head_front':[0,-0.10,1.555],'head_q34_l':[0.02,-0.10,1.555],'head_q34_r':[-0.02,-0.10,1.555],'head_high_front':[0,-0.09,1.57]},
     'temple':  {'head_front':[0.075,-0.06,1.52],'head_q34_l':[0.075,-0.06,1.52],'head_q34_r':[-0.075,-0.06,1.52]},
     'ear':     {'head_profile_l':[0.08,0.0,1.48],'head_profile_r':[-0.08,0.0,1.48],'head_front':[0.085,0,1.48]},
     'crown':   {'head_profile_l':[0,0.0,1.62],'head_q34_high':[0,0.0,1.62],'head_front':[0,0,1.63],'head_back':[0,0.05,1.60]}}
if __name__=='__main__':
    out=[dict(SH['head_front'],name='zz_settle')]+[SH[v] for v in VALL]
    for r,d in REG.items():
        for v,c in d.items(): out.append(dict(SH[v],name=f'{r}_{v}',target=[float(x) for x in b2g(np.array(c,float))],ortho=SH[v]['ortho']/ZOOM))
    json.dump(out,open(HD+'/shots.json','w'),indent=1); print(len(out),'shots')
