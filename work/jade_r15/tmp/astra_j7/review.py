"""Register the four views and create anonymized lossless reader cards."""
import json
import random
import cv2
import numpy as np
from badge import HERE, J6
from panels import C
from patch_stats import measures

def write_json(path, data):
    path.write_text(json.dumps(data,indent=2)+'\n')

def evaluate(tag, blank, sleeve_id):
    data = measures(str(HERE/'audit'/tag), str(blank))
    for view, item in data.items():
        im = C.render(str(sleeve_id), view).astype(int)
        y = round(item['center'][1])
        xs = np.flatnonzero(im[y,:,1] - np.maximum(im[y,:,0],im[y,:,2]) > 35)
        item['edges'] = [int(xs[0]),int(xs[-1])]
        item['fraction'] = round((item['center'][0]-xs[0])/float(np.ptp(xs)),3)
    return data

# Each crop retains the entire sleeve and shoulder to judge placement.
boxes = {'front':(236,222),'q34':(225,222),'profile':(149,222),'back':(55,222)}
def frames(view):
    return {
        'drawing':C.drawing(view)[0],
        'new':C.render(str(HERE/'audit/aj70'),view),
        'old':C.render(str(J6/'audit/aj6_core_j1c'),view)
    }

def crop(im,view,scale):
    x,y = boxes[view]
    roi=im[y:y+162,x:x+162]
    return cv2.resize(roi,None,fx=scale,fy=scale,interpolation=cv2.INTER_NEAREST)

def review():
    sides = ['new','old','old','new']
    key={}
    panels={}
    for v in C.views:
        panels[v]=frames(v)
    for reader in (1,2):
        cards = []
        for i,view in enumerate(C.views):
            a = sides[i]
            if reader==2: a = 'old' if a=='new' else 'new'
            cards.append((view,a,'new' if a=='old' else 'old'))
        cards.append(('q34' if reader==1 else 'back','old','old'))
        random.Random(335+reader).shuffle(cards)
        dest=HERE/'readers'/f'r{reader}';dest.mkdir(exist_ok=True)
        for i,(v,a,b) in enumerate(cards,1):
            left,ref,right=[crop(panels[v][side],v,3) for side in (a,'drawing',b)]
            rule=np.full((len(ref),5,3),240,'uint8')
            card=np.hstack([left,rule,ref,rule,right])
            file=dest/f'card{i}.png'
            cv2.imwrite(str(file),card)
            image=cv2.imread(str(file))
            identical=np.array_equal(image[:,:len(ref)],image[:,-len(ref):])
            assert identical==(a==b)
            key[f'r{reader}/{i}']={'view':v,'left':a,'right':b,'identical':identical}
    write_json(HERE/'audit/reader_key.json',key)
    rows=[]
    for v in C.views:
        d=panels[v]['drawing'];n=panels[v]['new']
        hdr=np.full((52,896,3),247,'uint8')
        for x,t in ((16,v.replace('q34','Three-quarter').capitalize()+'  /  drawing'),(464,'aj70')):
            cv2.putText(hdr,t,(x,35),cv2.FONT_HERSHEY_SIMPLEX,.82,(38,38,38),2,cv2.LINE_AA)
        zoom=[cv2.resize(crop(im,v,1),(448,448),interpolation=cv2.INTER_NEAREST) for im in (d,n)]
        rows.append(np.vstack([hdr,np.hstack([d,n]),np.hstack(zoom)]))
    cv2.imwrite(str(HERE/'aj_jade_sheet.jpg'),np.hstack(rows),[cv2.IMWRITE_JPEG_QUALITY,94])

if __name__=='__main__':
    write_json(HERE/'audit/patch.json',evaluate('aj70',HERE/'audit/blank',HERE/'audit/sleeve_id'))
    review()
