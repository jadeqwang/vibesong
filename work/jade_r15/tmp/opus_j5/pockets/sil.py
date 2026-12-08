"""print silhouette runs per row: sil.py chroma_dir view rows..."""
import sys,os,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body'
rd=os.path.abspath(sys.argv[1]);v=sys.argv[2];rows=list(map(int,sys.argv[3:]))
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
dm=C.drawing(v)[1];rm=C.mask(rd,v)
def runs(r):
  d=np.diff(np.r_[0,r.astype(int),0]);s=np.where(d==1)[0];e=np.where(d==-1)[0];return [(a,b-1) for a,b in zip(s,e) if b-a>3]
for y in rows: print(v,y,'D',runs(dm[y]),'R',runs(rm[y]))
