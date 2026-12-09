"""Build the bun team's hair/pencil-masked companion frames using its material IDs."""
import json
import cv2
import numpy as np
from release_audit import A,BUN,j6

def read(path):
    a=cv2.imread(str(path))
    if a is None: raise FileNotFoundError(path)
    return a

def accessory_mask(im, tag):
    b,g,r=cv2.split(tag.astype(int))
    return (g>im[:,:,1]) | ((g-r>45)&(g-b>45))

out=A/'proof/bun_accessory_masked'
out.mkdir(exist_ok=True)
for shot in json.loads((j6.OPUS/'audit/head_shots.json').read_text())[1:]:
    name=shot['name']+'.png'
    base=read(BUN/'proof/f'/name)
    pin=read(BUN.parent/'3d/proof/oj_core_j1c'/name)
    bun_id=read(BUN/'renders/id_f'/('proof_'+name))
    pin_id=read(BUN.parent/'3d_astra/renders/id_pin'/('proof_'+name))
    m=accessory_mask(base,bun_id)|accessory_mask(pin,pin_id)
    final=read(A/'proof/bun'/name)
    fixed=read(A/'proof/core'/name)
    final[m]=fixed[m]
    cv2.imwrite(str(out/name),final)
