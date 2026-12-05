from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'profile'))
import probe as p
import numpy as np,cv2,json
tag=sys.argv[1]
d=np.load(root/f'build/{tag}_base.npz')
v=d['Body/V'];T=d['Body/tri'];mid=v[T].mean(1)
p.tri=T[(abs(mid[:,0])<.105)&(mid[:,1]>1.24)]
p.diagnostic(tag,v)
rows=[]
for s in p.shots[:5]:
 name=s['name'];r=cv2.imread(str(p.ref/(name+'.png')));im=cv2.imread(str(root/f'metric/out/{tag}/{name}.png'))
 if 'profile' in name:
    x=425 if name.endswith('_l') else 647;y=607
 else:
    x={'head_front':513,'head_q34_l':660,'head_q34_r':372}[name];y=514
 cols=[a[y-147:y+147,x-165:x+165] for a in [r,im]]
 if 'profile' not in name:
    _,idx,_=p.render(p.project(s,v),T)
    band=np.load(root/f'tmp/o6/dband_{name}.npy');face=np.load(root/f'tmp/o6/dface_{name}.npy')
    out=im.copy();out[band&face&(idx<0)]=(0,170,255);out[band&~face&(idx>=0)]=(255,200,10)
    cols.append(out[y-147:y+147,x-165:x+165])
 else:cols.append(cols[1])
 rows.append(np.hstack(cols))
cv2.imwrite(str(root/f'finish/{tag}_probe.jpg'),cv2.resize(np.vstack(rows),None,fx=.73,fy=.73))
