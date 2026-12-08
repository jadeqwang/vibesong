"""Prove playing-body edits leave the approved head alone, with both gaze settings."""
from pathlib import Path
import sys,cv2,numpy as np,json
tag=sys.argv[1]
root=Path('audit')/tag;results={}
for mode,base in [('eyes',Path('audit/ag14eyes')),('match',Path('../astra_guitar/audit/out/ag14/ag14_match'))]:
 results[mode]={}
 for s in json.load(open(f'audit/{tag}_{mode}.json')):
  name=s['name'];f=name+'.png'
  def read(p):
   x=cv2.imread(str(p));assert x is not None,p
   return x.astype('int16')
  a=read(base/f);b=read(root/f'{mode}off'/f);c=read(root/mode/f);id=read(root/f'{mode}id'/f)
  cloth=((id[:,:,0]+id[:,:,2])/2-id[:,:,1]>60)
  cloth=cv2.dilate(cloth.astype('uint8'),np.ones((3,3),'uint8')).astype(bool)
  ys=np.where(cloth)[0];row=int(ys.min()) if len(ys) else len(id)
  delta=np.max(abs(a-b),2)[:row];actual=np.max(abs(a-c),2)[:row];y,x=np.nonzero(actual)
  res=dict(collar_row=row,changed_without_eye_fix=int(np.count_nonzero(delta)),largest_difference_without_eye_fix=int(delta.max(initial=0)),changed_with_eye_fix=int(len(x)),changed_bbox=[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(x) else [])
  n,_,stats,_=cv2.connectedComponentsWithStats((actual>0).astype('uint8'))
  res['components']=[list(map(int,z)) for z in stats[1:] if z[-1]>3];results[mode][name]=res
Path(f'audit/{tag}_playing_pixels.json').write_text(json.dumps(results,indent=1));print([(v,{k:(z['changed_without_eye_fix'],z['changed_with_eye_fix'],z['collar_row']) for k,z in r.items()}) for v,r in results.items()])

assert all(r['changed_without_eye_fix']==0 for group in results.values() for r in group.values()), 'Playing head differs with original gaze'
