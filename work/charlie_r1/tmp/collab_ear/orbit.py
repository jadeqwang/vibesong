"""tmp/collab_ear/orbit.py OUTPREFIX [per=28] : dense ear-junction orbit shot batches (COLLAB ears, Charlie).
o_<S><yaw>_<pitch> = whole head 640 (ortho .42, cover-20 layout); e_... = ear-root close-up 768 (ortho .13, ~4x head scale).
S: R = Charlie's right ear (negative camera yaw), L = left. Expressions: x_smile / x_sing at 45 and 75."""
import json,sys
pre=sys.argv[1]; per=int(sys.argv[2]) if len(sys.argv)>2 else 28
pose={"LeftArm":[0,0,-68],"RightArm":[0,0,68]}
def sh(name,yaw,pitch,close,side,shapes=None):
    sg=-1 if side=='R' else 1
    d=dict(name=name,yaw=sg*yaw,pitch=pitch,roll=0,pose=pose,shapes=shapes or {},gaze=[0,0])
    if close: d.update(target=[sg*0.076,1.462,0.004],res=[768,768],ortho=0.13)
    else: d.update(target=[0,1.47,0.0],res=[640,640],ortho=0.42)
    return d
P={-15:'pm15',0:'pp0',15:'pp15'}; S=[]
for side in 'RL':
    for close in (0,1):
        k='e' if close else 'o'
        for yaw in range(10,111,10):
            for p in (-15,0,15): S.append(sh(f'{k}_{side}{yaw:03d}_{P[p]}',yaw,p,close,side))
        for yaw in list(range(15,106,10))+[130,150]: S.append(sh(f'{k}_{side}{yaw:03d}_pp0',yaw,0,close,side))
        for ex in ('smile','sing'):
            for yaw in (45,75): S.append(sh(f'{k}_{ex}_{side}{yaw:03d}',yaw,0,close,side,{f'x_{ex}':1.0}))
settle=dict(S[0],name='zz_settle')
n=0
for i in range(0,len(S),per):
    json.dump([settle]+S[i:i+per],open(f'{pre}_{n:02d}.json','w')); n+=1
json.dump(S,open(f'{pre}_all.json','w'))
print(len(S),'shots',n,'batches')
