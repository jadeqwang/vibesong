import sys; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
ZOOM=3
REG={'hairline':([0.0,1.56,0.10],['head_front','head_q34_l','head_q34_r']),
     'temple':([0.075,1.50,0.05],['head_front','head_q34_l']),
     'ptemple':([0,1.53,0.04],['head_profile_l','head_profile_r']),
     'pear':([0,1.455,-0.02],['head_profile_l','head_profile_r'])}
import os
if os.environ.get('R8'):   # r8 cheek / jawline zooms (godot coords: x, y up, z forward)
    REG.update({'cheekp':([0.07,1.44,0.05],['head_front','head_q34_l','head_q34_r','head_q34_high','head_q34_low']),
                'cheekn':([-0.07,1.44,0.05],['head_front','head_q34_l','head_q34_r']),
                'jawp':([0.07,1.375,0.05],['head_front','head_q34_l','head_q34_r']),
                'jawn':([-0.07,1.375,0.05],['head_front','head_q34_l','head_q34_r']),
                'pjaw':([0,1.40,0.02],['head_profile_l','head_profile_r'])})
if __name__=='__main__':
    out=[dict(SH['head_front'],name='zz_settle')]+[SH[v] for v in V7]
    out.append(dict(SH['head_front'],name='head_back',yaw=180.0,pitch=0.0,roll=0.0,target=[0,1.40,0.0],ortho=0.62,gaze=[0,0]))
    for r,(c,vs) in REG.items():
        for v in vs: out.append(dict(SH[v],name=f'{r}_{v}',target=[float(x) for x in c],ortho=SH[v]['ortho']/ZOOM))
    json.dump(out,open(H3+('/shots8.json' if os.environ.get('R8') else '/shots.json'),'w'),indent=1); print(len(out),'shots')
