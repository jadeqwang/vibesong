# r6/orb.py TAG [set] : small Godot eye orbit (fixed set) -> metric/out/TAG/r6orb/sheet.jpg ; render.sh takes the GPU lock itself
import json,subprocess,sys,os
from pathlib import Path
import cv2,numpy as np
os.chdir('/home/jade/Documents/vibesong/work/max_r1');os.environ['TMPDIR']=str(Path('tmp').resolve())
tag=sys.argv[1];out=Path('metric/out')/tag/'r6orb';out.mkdir(parents=True,exist_ok=True)
neutral=json.load(open('build/'+tag+'_shots.json'));expr=json.load(open('build/'+tag+'_expr_shots.json'))
E={s['name']:s for s in expr}
poses={'open':neutral[0],'half':dict(neutral[0],shapes={'u_eye-left-closure':.5,'u_eye-right-closure':.5}),
       'closed':E['head_front_blink'],'smile':E['head_front_smile'],'sing':E['head_front_sing'],'qsmile':E['head_q34_smile']}
SET=[('open',-5,y) for y in (-85,-65,-45,-30,-15,0,10,20,30,45,65,85)]+[('open',15,0),('open',-18,30)]+\
    [('half',-5,y) for y in (0,40,75)]+[('closed',-5,y) for y in (0,45)]+[('smile',-5,0),('smile',-5,40),('sing',-5,-35),('sing',-5,20),('qsmile',-5,0),('qsmile',-5,30),('qsmile',-5,-30)]
shots=[]
for pose,pitch,yaw in SET:
    sh=poses[pose];shots.append(dict(sh,name=f'{pose}_p{pitch:+03d}_y{yaw:+04d}',pitch=pitch,yaw=yaw,roll=0,target=[0,1.486,.084],ortho=.151,res=[384,384]))
f=out/'shots.json';f.write_text(json.dumps([dict(shots[0],name='zz_settle')]+shots))
if 'norender' not in sys.argv:
    subprocess.run(['nice','-n','10','godot/render.sh',f'build/{tag}.glb',str(f),str(out),f'build/{tag}_look.json'],check=True,stdout=subprocess.DEVNULL)
tiles=[]
for s in shots:
    im=cv2.imread(str(out/(s['name']+'.png')))
    t=cv2.resize(im[100:280],(288,135));cv2.putText(t,s['name'],(3,12),0,.38,(0,70,255),1);tiles.append(t)
while len(tiles)%6:tiles.append(np.full_like(tiles[0],240))
cv2.imwrite(str(out/'sheet.jpg'),np.vstack([np.hstack(tiles[i:i+6]) for i in range(0,len(tiles),6)]),[cv2.IMWRITE_JPEG_QUALITY,90])
print('ORB',out/'sheet.jpg')
