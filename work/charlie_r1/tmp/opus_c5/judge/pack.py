"""Make position-balanced anonymous panels from a declared list of drawing/render crops."""
import json
import random
import sys
from pathlib import Path

import cv2
import numpy as np
from ac_measure import cam

drawing = cv2.imread('../../../../assets/concepts/charlie_turn_r1/body_turn.png')
spec = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2])
rng = random.Random(int(sys.argv[3]))
directions = {}
for tag in dict.fromkeys(item['tag'] for item in spec):
    ix = [i for i, row in enumerate(spec) if row['tag'] == tag]
    first_side = bool(rng.randrange(2))
    order = [first_side ^ bool(n % 2) for n in range(len(ix))]
    rng.shuffle(order)
    directions.update(zip(ix, order))

def panel(item, side_a, control):
    i = item['view']
    a, b = cam[i]['crop']
    ref = cv2.imread(item['ref_file']) if 'ref_file' in item else drawing[:,a:b]
    name = f'xcc_body_p{i}.png'
    old = cv2.imread(str(Path(item.get('base','r_oc02')) / item.get('name',name)))
    new = cv2.imread(str(Path(item['source']) / item.get('name',name)))
    y0,y1,x0,x1 = item['crop']
    def cut(image, box):
        y0,y1,x0,x1 = box
        return image[y0:y1,x0:x1]
    ref = cut(ref, item.get('refcrop',item['crop']))
    old,new = cut(old,item['crop']),cut(new,item['crop'])
    if not control:
        assert np.any(old!=new), item
    size=(item.get('width',335), int(ref.shape[0]*item.get('width',335)/ref.shape[1]))
    def resize(im):
        return cv2.resize(im, size, interpolation=cv2.INTER_CUBIC)
    left,right = (new,old) if side_a else (old,new)
    if control:right=left
    tiles=[]
    for label,img in [('A',left),('Drawing',ref),('B',right)]:
        img=resize(img); line=np.full((32,size[0],3),255,np.uint8)
        cv2.putText(line,label,(8,23),cv2.FONT_HERSHEY_SIMPLEX,.6,(32,32,32),1,cv2.LINE_AA)
        tiles.append(np.vstack([line,img]))
    return np.hstack(tiles)

key={}
for reader in range(2):
    folder=out / ('birch','elm')[reader]
    folder.mkdir(exist_ok=True,parents=True)
    items=list(enumerate(spec))
    control=rng.randrange(len(spec))
    items.append((-1,spec[control]))
    rng.shuffle(items)
    answers=[]
    for n,(idx,item) in enumerate(items,1):
        left = directions[control if idx == -1 else idx] ^ bool(reader)
        target=panel(item,left,idx==-1)
        cv2.imwrite(str(folder/f'{n:02}.png'),target)
        answers.append(dict(n=n,tag=item['tag'] if idx>=0 else 'control',description=item.get('name',item['view']),side=('A' if left else 'B') if idx>=0 else 'same'))
    key[folder.name]=answers
(out/'key.json').write_text(json.dumps(key,indent=2)+'\n')
