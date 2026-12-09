"""Recreate the bun team's separate hair/pencil-mask test at the canonical cameras."""
from panels import *
import json

def mask(beauty,tag):
    return ((tag[:,:,1]>beauty[:,:,1]) |
        ((tag[:,:,1].astype(int)-tag[:,:,2]>45)&(tag[:,:,1].astype(int)-tag[:,:,0]>45)))
def load(path):
    a=cv2.imread(str(path))
    if a is None:raise FileNotFoundError(path)
    return a
root=HERE/'../../../jade_bun/3d_astra'
out=HERE/'audit/proof/bun_transfer_hair_masked';out.mkdir(exist_ok=True)
for sh in json.loads((OPUS/'audit/head_shots.json').read_text())[1:]:
    v=sh['name']
    # The original team generated these IDs with only hair/pencils emissive.
    # Compute coverage against the *matching old beauty* for each ID, independent of the jacket.
    pin=load(root.parent/'3d/proof/oj_core_j1c'/(v+'.png'))
    old=load(root/'proof/final'/(v+'.png'))
    mp=mask(pin,load(root/'renders/id_pin'/('proof_'+v+'.png')))
    mb=mask(old,load(root/'renders/id_final'/('proof_'+v+'.png')))
    im=load(HERE/'audit/proof/bun_transfer'/(v+'.png'))
    newpin=load(HERE/'audit/proof/aj6_core_j1c'/(v+'.png'))
    im[mp|mb]=newpin[mp|mb];cv2.imwrite(str(out/(v+'.png')),im)
