"""outer leg edges per row (ignoring <=12px strap runs): edges.py chroma_dir [view]"""
import sys,os,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body'
rds=[os.path.abspath(r) for r in sys.argv[1:]]
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
def ext(r):
  d=np.diff(np.r_[0,r.astype(int),0]);s=np.where(d==1)[0];e=np.where(d==-1)[0]-1
  k=[(a,b) for a,b in zip(s,e) if b-a>14]; return (k[0][0],k[-1][1]) if k else (-1,-1)
for v in ['front','back','profile']:
  ms=[C.drawing(v)[1]]+[C.mask(rd,v) for rd in rds]
  print(v,'row: D(l,r) then renders (l,r)')
  for y in range(540,900,10): print(y,*[ext(m[y]) for m in ms])
