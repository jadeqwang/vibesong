"""Offline CPU silhouette/occlusion validation using the metric's solved Godot cameras."""
from preview import *
from scipy import ndimage
def project(s,p):
    yaw,pitch,roll=np.deg2rad([s['yaw'],s['pitch'],s['roll']]); cp,sp=np.cos(pitch),np.sin(pitch);cy,sy=np.cos(yaw),np.sin(yaw);cr,sr=np.cos(roll),np.sin(roll)
    right=np.array([cy,0.,-sy]);back=np.array([sy*cp,sp,cy*cp]);up=np.cross(back,right)
    q=(p-s['target'])@np.stack((cr*right+sr*up,-sr*right+cr*up,back)).T
    q[:,0]=512+q[:,0]*1024/s['ortho'];q[:,1]=512-q[:,1]*1024/s['ortho'];return q
def game(v):
    dy=float(np.load(D/'wrap_wrap.npz')['dy'])
    return np.column_stack((v[:,0],v[:,2],dy-v[:,1]))
def reference(name):
    a=np.array(Image.open(ref/f'{name}.png').convert('RGB')).astype(float); r,g,b=a.transpose(2,0,1)
    sil=(r-b>19)|(r<135);sil=ndimage.binary_fill_holes(sil);sil=ndimage.binary_closing(sil,iterations=1)
    cap=((r-b>27)&(r-g>11)&(r>80)&((r-g)/np.maximum(g-b,1)<1.35)) & (np.indices(r.shape)[0]<490)
    cap=ndimage.binary_opening(cap,iterations=2);cap,num=ndimage.label(cap)
    if num:
        cid,counts=np.unique(cap[:200][cap[:200]>0],return_counts=True)
        cap=cap==cid[np.argmax(counts)] if len(cid) else cap<0
    cap=ndimage.binary_fill_holes(cap);cap|=((r-b>27)&(r-g>11)&(r>72)&(ndimage.distance_transform_edt(~cap)<33));cap=ndimage.binary_closing(cap,iterations=3)
    return a.astype('uint8'),sil,cap
def scores(shots_path,base,save=True):
    cams=json.load(open(shots_path));out={}; canv=[]
    z=np.load(base);v=z['Body/V'];t=z['Body/tri'];meshes=[(v,t,None,None)]+[(game(v),t,uv,im) for v,t,uv,im in map(load,['fringe','cap','crown'])]
    for s in cams:
        name=s['name']
        if not (ref/f'{name}.png').exists():continue
        for bare in ([False,True] if name=='head_front' else [False]):
            key='head_front_nocap' if bare else name
            a,mask,rc=reference(key); pix=np.zeros((1024,1024),int); dep=np.full((1024,1024),-np.inf); rgb=np.full((1024,1024,3),205,np.uint8)
            for part in ([0,3] if bare else [0,1,2]):
                v,t,uv,im=meshes[part];d,ids,w=render(project(s,v),t);sel=d>dep;dep[sel]=d[sel];pix[sel]=part+1;rgb[sel]=[189,144,111]
                if uv is not None:
                    ws=w[sel];ws=np.c_[1-ws.sum(1),ws];uu=(ws[:,:,None]*uv[ids[sel]]).sum(1);rgb[sel]=im[np.clip(((1-uu[:,1])*len(im)).astype(int),0,len(im)-1),np.clip((uu[:,0]*im.shape[1]).astype(int),0,im.shape[1]-1)]
            sel=pix>0;both=(sel&mask)[:650].sum();union=(sel|mask)[:650].sum()
            ss={'silhouette_y_lt_650':float(both/union)}
            if not bare:ss['cap_iou']=float(((pix==3)&rc).sum()/((pix==3)|rc).sum())
            out[key]=ss
            im=Image.fromarray(rgb).crop((0,0,1024,660)).resize((310,200));ri=Image.fromarray(a).crop((0,0,1024,660)).resize((310,200));canv.append((im,ri))
    if save:
        json.dump(out,open(W/'scores_wrap.json','w'),indent=2);can=Image.new('RGB',(310*5,400*((len(canv)+4)//5)))
        for i,(im,ri) in enumerate(canv):can.paste(im,(i%5*310,i//5*400));can.paste(ri,(i%5*310,i//5*400+200))
        can.save(W/'scores_wrap.jpg',quality=92)
    return out
if __name__=='__main__':
    print(scores(W.parent/'metric/out/wrap/shots.json',W.parent/'build/r13d_base.npz'))
