from lib import *; from refprep import masks
t=sys.argv[1]; o=[]
for v in ['head_profile_l','head_profile_r','head_front']:
    im=cv2.imread(f'out/{t}_r/{v}.png'); m=masks(im); F=ref_masks(v)['face']; vis=im.copy()
    vis[F&~m['face']]=(0,0,255); cs,_=cv2.findContours(F.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(vis,cs,-1,(0,220,0),1)
    o.append(vis[80:780,160:860]); print(v,F.sum(),(F&~m['face']).sum())
cv2.imwrite(f'out/{t}_loss.jpg',np.hstack(o))
