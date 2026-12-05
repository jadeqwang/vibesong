# peek.py TAG : compact review image (renders row of the overview + fringe + crown zooms) -> scratch v.jpg
import sys, cv2, numpy as np
T=sys.argv[1]; o=cv2.imread(f'out/{T}_over.jpg'); top=o[:222*4]; r=np.vstack([o[0:222],o[222:444]])
s=lambda x,f: cv2.resize(x,(int(x.shape[1]*f),int(x.shape[0]*f)))
z=np.hstack([s(cv2.imread(f'out/{T}_fringe.jpg'),0.5)[:, :540], s(cv2.imread(f'out/{T}_crown.jpg'),0.5)[:, :540], s(cv2.imread(f'out/{T}_ear.jpg'),0.5)[:, :420]])
z=cv2.resize(z,(1500,int(z.shape[0]*1500/z.shape[1])))
cv2.imwrite('/tmp/claude-1000/s/254031599280/scratchpad/v.jpg',np.vstack([r,z]))
