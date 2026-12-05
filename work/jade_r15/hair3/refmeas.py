# hair matte per reference view (out/matte_<v>.png) + silhouette measurements in metres (Blender coords)
import sys, cv2; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
def matte(v):
    im=cv2.imread(f'{R2}/{v}.png'); V=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)[...,2].astype(np.float32)/255
    hard=(V<0.36).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(hard,connectivity=8); k=1+np.argmax(st[1:,4]); return lab==k
if __name__=='__main__':
    for v in V5+['head_back']:
        m=matte(v); cv2.imwrite(f'{H3}/out/matte_{v}.png',m.astype(np.uint8)*255)
    c=cam('head_front'); m=matte('head_front')
    print('FRONT rows: z, xL, xR (hair outer), inner edges at that row')
    for py in range(20,1024,40):
        xs=np.nonzero(m[py])[0]
        if len(xs)==0: continue
        # runs
        d=np.diff(xs); br=np.nonzero(d>6)[0]; runs=[]; s=0
        for b in list(br)+[len(xs)-1]: runs.append((xs[s],xs[b])); s=b+1
        P=lambda px: unproj(c,[px],[py])[0]
        print(f'py {py} z {P(0)[2]:.3f} runs '+' '.join(f'[{P(a)[0]:+.3f},{P(b)[0]:+.3f}]' for a,b in runs if b-a>3))
    for v in ['head_profile_r','head_profile_l']:
        c=cam(v); m=matte(v); print(v,'rows: z, y extents (blender y, + = back)')
        for py in range(0,1024,40):
            xs=np.nonzero(m[py])[0]
            if len(xs)==0: continue
            d=np.diff(xs); br=np.nonzero(d>6)[0]; runs=[]; s=0
            for b in list(br)+[len(xs)-1]: runs.append((xs[s],xs[b])); s=b+1
            P=lambda px: unproj(c,[px],[py])[0]
            print(f'py {py} z {P(0)[2]:.3f} runs '+' '.join(f'[{P(a)[1]:+.3f},{P(b)[1]:+.3f}]' for a,b in runs if b-a>3))
