import sys,cv2,numpy as np
from am_standing import registered
for v,d,im,m,reg in registered(sys.argv[1]):
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);row=290
    for r in (270,280,290,300):
        h=hsv[r,:,0].astype(float);s=hsv[r,:,1];val=hsv[r,:,2];xs=np.flatnonzero(m[r])
        lo,hi=xs[0],xs[-1];sl=(s>120)&(val>60)
        # left side: first sleeve pixels from lo
        segs=[]
        for a,b,step in ((lo,hi,1),(hi,lo,-1)):
            i=a;th=[]
            while i!=b and (sl[i] or not th) and abs(i-a)<120:
                if sl[i]:th.append(h[i]/179*360-180)
                i+=step
            segs.append((abs(i-a),round(float(np.median(th[-4:])),0) if th else None))
        print(v,r,segs)
