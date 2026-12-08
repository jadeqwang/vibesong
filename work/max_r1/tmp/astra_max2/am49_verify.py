"""Measure the eye correction and check unrelated rendered pixels and GLB payloads."""
import hashlib,json,sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from xmg_rig import Rig

tag=sys.argv[1]
audit=Path('audit');root=audit/tag
def rgb(path):return np.asarray(Image.open(path).convert('RGB')).astype('int16')
def delta(a,b):return np.max(abs(a-b),axis=2)
def summary(mask):
    y,x=np.where(mask)
    return dict(pixels=len(x),bbox=[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(x) else [])
def polygon_stats(im,box):
    x,y,X,Y=box;c=im[y:Y,x:X]
    return dict(box=box,count=(Y-y)*(X-x),mean_rgb=np.round(c.mean((0,1)),1).tolist(),median_red_minus_blue=float(np.median(c[:,:,0]-c[:,:,2])))
result={}
standing={}
for p in sorted((audit/'am40/basebody').glob('*.png')):
    mask=delta(rgb(p),rgb(audit/'am31/basebody'/p.name))
    assert mask.max()==0
    standing[p.name]=summary(mask)
assert len(standing)==4
result['standing_four_views_against_am31']=standing
for mode in ['eyes','match','detail']:
    expected={shot['name']+'.png' for shot in json.loads((audit/f'{tag}_{mode}.json').read_text())}
    assert {p.name for p in (root/mode).glob('*.png')}==expected
    data={}
    for p in sorted((root/mode).glob('*.png')):
        d=delta(rgb(p),rgb(audit/'am32'/mode/p.name))
        data[p.name]=summary(d)
        if mode=='eyes' and p.stem in ('eye_-16_0','eye_0_0'):
            rois={'eye_-16_0':[(234,151,357,240),(407,151,504,240)],
                  'eye_0_0':[(192,146,326,246),(390,149,507,242)]}[p.stem]
            for x,y,X,Y in rois:d[y:Y,x:X]=0
            assert not d.any()
            data[p.name].update(outside_orbits=int(np.count_nonzero(d)))
    result['changes_vs_am32_'+mode]=data
art=rgb('../../../../assets/concepts/max_turn_r1/body_guitar.png')
body=rgb(audit/'am40/probe/eye_-16_0_body.png')
bg=body[-1,-1]
outline=cv2.dilate((abs(body-bg).max(2)>10).astype('uint8'),np.ones((3,3),'uint8'))>0
result['quarter_near_sclera']={'drawing':polygon_stats(art,(1035,148,1040,150))}
result['quarter_far_margin_pixels_beyond_one_pixel_body_tolerance']={}
for t in ('am32',tag):
    a=rgb(audit/t/'eyes/eye_-16_0.png')
    result['quarter_near_sclera'][t]=polygon_stats(a,(278,194,301,203))
    result['quarter_far_margin_pixels_beyond_one_pixel_body_tolerance'][t]=int(((abs(a-bg).max(2)>10)&~outline)[166:225,461:492].sum())
# Original rig, old primitive payloads, embedded textures, body and instrument
# are binary identical except the hold displacement of the far lid strip.
g0,g1=[Rig('build/'+t+'.glb',meshes=()).g for t in ('am32',tag)]
mesh=lambda g:{m['name']:m for m in g.J['meshes']}
m0,m1=mesh(g0),mesh(g1)
for key in ('skins','textures','images','materials','nodes'):
    x=g0.J[key];y=g1.J[key][:len(x)]
    if key=='nodes':
        for a,b in zip(x,y):
            if 'children' in a and a['children']!=b['children']:
                assert b['children'][:len(a['children'])]==a['children']
                assert all(g1.J['nodes'][i]['name'].startswith('MaxQuarterLid') for i in b['children'][len(a['children']):])
                b=dict(b,children=a['children'])
            assert a==b
    else:assert x==y,key
allowed=m0['MaxFretLidLeftEye']['primitives'][0]['targets'][0]['POSITION']
allowed_view=g0.J['accessors'][allowed]['bufferView']
for i,(a,b) in enumerate(zip(g0.J['bufferViews'],g1.J['bufferViews'])):
    assert a==b
    off=a.get('byteOffset',0);n=a['byteLength']
    if i!=allowed_view:assert g0.bin[off:off+n]==g1.bin[off:off+n],i
for name,m in m0.items():
    if name in ('Upper1','Lower1'):
        nextm=m1[name];assert nextm['extras']['targetNames']==m['extras']['targetNames']+['FretGaze']
        for a,b in zip(m['primitives'],nextm['primitives']):
            assert dict(b,targets=b['targets'][:-1])==a
    else:assert m==m1[name],name
a,b=[next(a for a in g.J['animations'] if a['name']=='Max Guitar Hold') for g in (g0,g1)]
for k in ['channels','samplers']:assert b[k][:len(a[k])]==a[k]
new=[]
for c in b['channels'][len(a['channels']):]:
    name=g1.J['nodes'][c['target']['node']]['name'];sam=b['samplers'][c['sampler']]
    vals=g1.get(sam['output']).reshape(2,-1)
    assert m1[name]['extras']['targetNames'][-1]=='FretGaze' and not np.any(vals[:,:-1]) and np.all(vals[:,-1]==1)
    assert all(v==0 for v in m1[name]['weights'])
    new.append(name)
result['asset_checks']=dict(original_buffer_views_checked=len(g0.J['bufferViews']),original_mesh_count=len(m0),modified_original_buffer='MaxFretLidLeftEye hold-only POSITION deltas',new_hold_tracks=new,added_meshes=sorted(set(m1)-set(m0)))
result['standing_sha256']=hashlib.sha256(Path('build/am31.glb').read_bytes()).hexdigest()
(audit/f'{tag}_round2_measurements.json').write_text(json.dumps(result,indent=2)+'\n')
