"""Collect release gates, silhouette measurements and the verified report inputs."""
from panels import *
from patch_stats import OUTLINE,bbox,measures
from head_pixels import check
from reader_results import VOTES,decode
import json,os,re,subprocess

def save(name,data):
    (HERE/'audit'/name).write_text(json.dumps(data,indent=1)+'\n')
def run():
    os.chdir(HERE)
    drawing_bounds={'front':(300,346),'q34':(280,340),'profile':(195,269),'back':(104,162)}
    patch={'drawing':{v:bbox(box) for v,box in OUTLINE.items()}}
    for label,ink,blank in [
        ('oj_core',OPUS/'audit/out/oj_core/body',OPUS/'tmp/r_patch_none'),
        ('oj_core_j1c','base','none'),('aj60','aj6f','aj6f_blank'),('aj6_core_j1c','aj6_core_j1c','final_blank')]:
        patch[label]=measures(ink,blank)
    assert patch['aj60']==patch['aj6_core_j1c']
    save('patch.json',patch)
    fractions={}
    for v,(left,right) in drawing_bounds.items():
        c=patch['drawing'][v]['center'];fractions[v]={'drawing':dict(edges=[left,right],fraction=round((c[0]-left)/(right-left),2))}
        for tag,rd,key in [('base','base_arm_id','oj_core_j1c'),('final','final_arm_id','aj60')]:
            im=C.render(str(HERE/'audit'/rd),v).astype(int);c=patch[key][v]['center']
            y=round(c[1]) if c else round(patch['drawing'][v]['center'][1])
            x=np.flatnonzero(im[y,:,1]-np.maximum(im[y,:,0],im[y,:,2])>35)
            fractions[v][tag]=dict(edges=[int(x.min()),int(x.max())],fraction=round(float((c[0]-x.min())/np.ptp(x)),2) if c else None)
    save('sleeve_position.json',fractions)
    metrics={}
    for tag in ('base','aj60','aj61','aj62','aj6_core_j1c','bun_base','bun_transfer'):
        masked=tag+'_masked' if not tag.startswith('bun') else 'bun_transfer_hair_masked'
        modes={'unmasked':tag}
        if tag!='bun_base':modes['hair_pencil_masked' if tag.startswith('bun') else 'garment_masked']=masked
        metrics[tag]={}
        for kind,name in modes.items():
            p=HERE/'audit/proof'/name/'scores.json'
            line=subprocess.check_output([sys.executable,str(OPUS/'tools/cells.py'),str(p)],text=True)
            n,d=map(int,re.search(r'CELLS (\d+)/(\d+)',line).groups())
            metrics[tag][kind]=[n,d]
            assert d==39 and (n==39 or tag.startswith('bun') and kind=='unmasked')
    save('gates.json',metrics)
    other={}
    for tag in ('aj63','stance','aj6h','aj6k'):
        rgb=check('base',tag)
        assert all(v['above_collar']==0 for v in rgb.values())
        other[tag]={'pixels':rgb}
        for suffix,label in [('','unmasked'),('_masked','garment_masked')]:
            p=HERE/'audit/proof'/(tag+suffix)/'scores.json'
            line=subprocess.check_output([sys.executable,str(OPUS/'tools/cells.py'),str(p)],text=True)
            assert 'CELLS 39/39 []' in line
            other[tag][label]=[39,39]
    save('other_gates.json',other)
    pixels={tag:check('base',tag) for tag in ('aj60','aj61','aj62','aj6_core_j1c')}
    bun=check('bun_base','bun_transfer')
    assert all(row['above_collar']==0 for m in [*pixels.values(),bun] for row in m.values())
    save('head_pixels.json',pixels);save('bun_pixels.json',{'bun_transfer':bun})
    id_pixels={}
    for v in pixels['aj6_core_j1c']:
        a,b,old_id,new_id=(cv2.imread(str(HERE/rd/(v+'.png'))) for rd in
            ('audit/proof/base','audit/proof/aj6_core_j1c','audit/id','audit/id_aj6_core_j1c'))
        covered=(a!=old_id).any(2)|(b!=new_id).any(2)
        changed=(a!=b).any(2)
        assert not (changed&~covered).any()
        id_pixels[v]=dict(delta_pixels=int(changed.sum()),outside_both_garment_masks=0,above_collar=int(changed[:700].sum()))
    save('garment_id_pixels.json',id_pixels)
    save('readers.json',{name:decode(name,votes) for name,votes in VOTES.items()})
    sheet=cv2.imread('aj_jade_sheet.jpg')
    assert sheet.shape==(2056,3640,3)
    print('Checked badge isolation, score cells, RGB head gates, blind controls and sheet dimensions.')
if __name__=='__main__':
    run()
