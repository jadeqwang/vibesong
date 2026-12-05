"""Actual 4x ortho shots and untouched drawing crops at the identical camera framing."""
from probe import *
import os
tag=sys.argv[1];rd=root/f'metric/out/{tag}/region';rd.mkdir(parents=True,exist_ok=True)
views={s['name']:s for s in shots}
regions={'chin':{'head_profile_l':(401,644),'head_profile_r':(661,651)},'ear':{'head_q34_l':(687,443),'head_q34_r':(362,445)},'mouth':{'head_front':(514,558),'head_q34_l':(443,558),'head_q34_r':(565,552)}}
batch=[]
for region,sv in regions.items():
    for name,(x,y) in sv.items():
        if region=='mouth':
            mp=np.load(root/f'metric/ref/{name}_mp.npy');x,y=mp[13,:2].round().astype(int)
        s=views[name];J=(project(s,np.eye(3))-project(s,np.zeros((3,3))))
        target=np.array(s['target'])+np.array([x-512,y-512,0])@np.linalg.inv(J)
        k=f'{region}_{name}';batch.append(dict(s,name=k,target=target.tolist(),ortho=s['ortho']/4))
        im=cv2.imread(str(ref/(name+'.png')));crop=im[y-128:y+128,x-128:x+128]
        cv2.imwrite(str(rd/(k+'_ref.png')),cv2.resize(crop,(1024,1024),interpolation=cv2.INTER_CUBIC))
    if 'score' in sys.argv:
        from importlib.util import spec_from_file_location,module_from_spec
        # The colour/scoring module expects the Charlie metric path early in sys.path.
        os.environ['LPIPS_DEVICE']='cpu'
        sys.path.insert(0,str(root/'metric'))
        spec=spec_from_file_location('colour_metrics',root/'metric/score.py');mod=module_from_spec(spec);spec.loader.exec_module(mod)
        result={}
        for name in sv:
            k=f'{region}_{name}'
            imgs=[cv2.resize(cv2.imread(str(rd/(k+suffix+'.png'))),(256,256),interpolation=cv2.INTER_AREA) for suffix in ['_ref','']]
            result[name]={'lpips':mod.lpips_d(*imgs,'alex'),'l1':float(abs(imgs[0].astype(float)-imgs[1]).mean())}
        (rd/(region+'_scores.json')).write_text(json.dumps(result,indent=1))
(root/f'profile/{tag}_zooms.json').write_text(json.dumps([dict(batch[0],name='zz_settle')]+batch))
