"""(bun c: compares against bun b = ../3d_astra final renders)
Compare full frames using independent per-material emission tags.
The pin composite restores authorized hair/prop pixels for the canonical scorer.
Stores exact counts against bun a and lossless binary masks of all differences.
"""
import argparse, json
from pathlib import Path
import cv2
import numpy as np
from lib3d import VIEWS

def read(folder,name):
    path=Path(folder)/(name+'.png')
    img=cv2.imread(str(path))
    if img is None: raise FileNotFoundError(path)
    return img
def mask(image,tag):
    # Full-coverage fragments are pure green. One or more covered MSAA
    # samples also make the tagged fragment green relative to its beauty pass.
    return (tag[:,:,1]>image[:,:,1]) | ((tag[:,:,1].astype(int)-tag[:,:,2]>45)&(tag[:,:,1].astype(int)-tag[:,:,0]>45))
def run(tag):
    result={}; dest=Path('proof')/(tag+'_masked'); dest.mkdir(exist_ok=True)
    for canon in [False,True]:
        views=[s['name'] for s in json.load(open('out/canon.json'))[1:]] if canon else VIEWS
        for v in views:
            prefix='proof_' if canon else ''
            pin=read('../3d/proof/oj_core_j1c' if canon else '../3d/renders/base',v)
            old=read('../3d_astra/proof/final' if canon else '../3d_astra/renders/final',v)   # starting build = bun b
            new=read(('proof/' if canon else 'renders/')+tag,v)
            tags=[read(f'../3d_astra/renders/id_{obj}',prefix+v) for obj in ['pin','final']]+[read(f'renders/id_{tag}',prefix+v)]
            m0,ma,mb=[mask(im,t) for im,t in zip([pin,old,new],tags)]
            changed=(new!=old).any(2); outside=changed&~(ma|mb)
            pin_diff=(new!=pin).any(2); outside_pin=pin_diff&~(m0|mb)
            # Row 700 is the canonical scorer's above-collar line; the
            # turnaround adds 256 rows of headroom above the 1024px crop.
            height=700 if canon else 956
            result[prefix+v]={'changed_full':int(changed.sum()),'changed_above_collar':int(changed[:height].sum()),
                'outside_accessories_above_collar':int(outside[:height].sum()),'outside_accessories_full':int(outside.sum()),
                'outside_accessories_vs_pin_full':int(outside_pin.sum())}
            d=Path('out')/('diff_masks_'+tag);d.mkdir(exist_ok=True)
            cv2.imwrite(str(d/(prefix+v+'.png')),changed.astype('uint8')*255)
            if canon:
                comp=new.copy(); m=m0|mb; comp[m]=pin[m]
                cv2.imwrite(str(dest/(v+'.png')),comp)
    for v in ['rear34_l','rear34_r']:
        old=read('../3d_astra/renders/final',v);new=read('renders/'+tag,v)
        ma=mask(old,read('../3d_astra/renders/id_final',v));mb=mask(new,read('renders/id_'+tag,v))
        changed=(old!=new).any(2)
        result[v]={'changed_full':int(changed.sum()),'outside_accessories_full':int((changed&~(ma|mb)).sum())}
        cv2.imwrite(f'out/diff_masks_{tag}/'+v+'.png',changed.astype('uint8')*255)
    Path(f'out/pixels_{tag}.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('tag');run(p.parse_args().tag)
