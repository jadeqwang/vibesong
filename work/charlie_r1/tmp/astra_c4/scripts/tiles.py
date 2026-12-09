"""Identify which coarse UV tiles contribute to MSAA pixels at the face edge, including mixed samples."""
import json,sys
from pathlib import Path
import cv2
import numpy as np
from ac_fabric import image_for,put_image
from ac_measure import masks
from male.xcc_glb import GLB
from uv_guard import face
from scipy.ndimage import binary_fill_holes
tag='ac4b'
P=Path('tmp/tiles');P.mkdir(exist_ok=True)
op=Path('../opus_c3/build')
shots=sum([json.loads((op/('oc02_'+k+'.json')).read_text()) for k in ['render','render_expr']],[])+json.load(open('tmp/all8boot.json'))[:4]
def indices(source_tag=tag):
    for shot in shots:
        n=shot['name']
        if 'settle' in n:continue
        turn=n.startswith('xcc_')
        prefix=['r_oc02',f'r_{source_tag}'] if turn else ['metric/out/oc02',f'metric/out/{source_tag}']
        a,b=[cv2.imread(str(Path(f)/(n+'.png'))) for f in prefix]
        if turn:
            top=int(np.where((masks(int(n[-1]),'r_oc02id')==2).any(1))[0][0])
            def use(im):
                lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int)
                m=(lab[:,:,1]>137)&(lab[:,:,0]>90)&(lab[:,:,2]>140)
                m[top:]=0;return binary_fill_holes(m)
        else:
            use=face
        bad=(a!=b).any(2)&(use(a)|use(b)).astype(bool)
        if bad.any():yield shot,bad
def prepare():
    look=json.load(open('ac_look.json'));look['Charlie_Ringlets']={'_shader':'uv_tiles'}
    (P/'look.json').write_text(json.dumps(look))
    groups=list(indices())
    for k in range(0,len(groups),3):
        seq=[]
        for s,m in groups[k:k+3]:
            for phase in range(6):
                seq.append(dict(s,name=s['name']+f'_{phase}',look={'Charlie_Ringlets':{'phase':phase}}))
        (P/f'batch{k//3}.json').write_text(json.dumps([dict(seq[0],name='zz_settle')]+seq))
def protect():
    b=GLB(f'build/{tag}.glb');img=image_for(b,'Charlie_Ringlets');h,w=img.shape[:2]
    mask=np.zeros((h,w),np.uint8)
    for sh,bad in indices():
        n=sh['name']
        zone=cv2.dilate(bad.astype('uint8'),np.ones((3,3),np.uint8)).astype(bool)
        frames=np.array([cv2.imread(str(P/f'{n}_{i}.png'))[zone,::-1].astype(int) for i in range(6)])
        # OpenCV's advanced indexing above gives channels in RGB order.
        for y in range(zone.sum()):
            black,white=frames[:2,y]
            if (white-black).min()<3:continue
            sig=frames[2:,y].ravel()[:10]
            z=np.tile(black,4)[:10];p=np.tile(white,4)[:10]
            allow0=sig<p-2;allow1=sig>z+2
            if np.any(~(allow0|allow1)):continue
            def possible(start):
                return [v for v in range(32) if all((allow1 if v&(1<<bit) else allow0)[start+bit] for bit in range(5))]
            for u in possible(0):
                for v in possible(5):
                    mask[v*h//32:(v+1)*h//32,u*w//32:(u+1)*w//32]=1
    dist=cv2.distanceTransform(1-mask,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    g=np.clip((dist-16)/12,0,1);g=g*g*(3-2*g)
    old=image_for(GLB('build/oc02.glb'),'Charlie_Ringlets')
    tex=np.rint(old.astype(float)+(img.astype(float)-old)*g[:,:,None]).astype('uint8')
    put_image(b,'Charlie_Ringlets',tex);b.save('build/ac4e.glb')
    print('protected tiles',int(mask.sum()//(h*w//1024)),'of 1024')
if __name__=='__main__':(prepare if sys.argv[1]=='prepare' else protect)()
