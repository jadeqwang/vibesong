"""Pixel gates, matched back-hair ablation, and decoded side-swapped reader cards."""
import json
import cv2
import numpy as np
from badge import HERE,J6,j6
from review import C,write_json

A=HERE/'audit'
BUN=HERE/'../../../jade_bun/3d_astra_f'

def pixels(base,tag):
    result={}
    for sh in json.loads((j6.OPUS/'audit/head_shots.json').read_text())[1:]:
        name=sh['name']+'.png'
        im,ref=[cv2.imread(str(path/name)) for path in (tag,base)]
        if im is None or ref is None: raise FileNotFoundError(name)
        diff=(im!=ref).any(2)
        rows=np.nonzero(diff)[0]
        result[name]={'above_collar':int(diff[:700].sum()),'whole_frame':int(diff.sum()),'first_changed_row':int(rows.min()) if rows.size else None}
        assert not diff[:700].any()
    return result

def hair():
    # Compute the back-disc footprint with hair hidden, then intersect with
    # the hair's actual rendered coverage. Threshold drift between separate
    # beauty renders cannot by itself establish a hair occlusion.
    from scipy.ndimage import distance_transform_edt
    def roi(folder):
        return C.render(str(A/folder),'back').astype(int)[280:373,73:143]
    bare,blank=roi('nohair_turn'),roi('nohair_blank_turn')
    footprint=np.abs(bare-blank).max(2)>40
    hull=cv2.convexHull(cv2.findNonZero(footprint.astype('uint8')))
    disc=cv2.fillConvexPoly(np.zeros_like(footprint,'uint8'),hull,1)>0
    tag,beauty=roi('hair_id'),roi('aj70')
    blue,green,red=cv2.split(tag)
    mask=(green>beauty[:,:,1]) | ((green-blue>45)&(green-red>45))
    distances=distance_transform_edt(~mask)
    with_hair=np.abs(beauty-roi('blank')).max(2)>40
    return dict(nohair_ink_pixels=int(footprint.sum()),with_hair_ink_pixels=int(with_hair.sum()),
                ink_mask_xor=int((with_hair!=footprint).sum()),disc_pixels=int(disc.sum()),
                covered_disc_pixels=int((disc&mask).sum()),
                hair_cover_share=float((disc&mask).sum()/disc.sum()),
                closest_hair_px=round(float(distances[disc].min()),2))

def decode_votes():
    votes={'r1':['right','left','tie','left','right'],'r2':['left','tie','left','right','right']}
    key=json.loads((A/'reader_key.json').read_text())
    for card,c in key.items():
        reader,idx=card.split('/')
        vote=votes[reader][int(idx)-1]
        c.update(vote=vote,result='control tie' if c['identical'] and vote=='tie' else 'tie' if vote=='tie' else c[vote])
    return key

def body():
    bounds=json.loads((J6/'audit/body_collar.json').read_text());out={}
    for v in C.views:
        base=C.render(str(J6/'audit/aj6_core_j1c'),v)
        im=C.render(str(A/'aj70'),v)
        row=bounds[v]['collar_plane_row']
        out[v]=dict(row=row,changed=int((base[:row]!=im[:row]).any(2).sum()))
        assert out[v]['changed']==0
    return out

if __name__=='__main__':
    write_json(A/'hair_cover.json',hair())
    write_json(A/'readers.json',decode_votes())
    write_json(A/'pixel_gates.json',{
        'body':body(),
        'core_head':pixels(J6/'audit/proof/aj6_core_j1c',A/'proof/core'),
        'bun_head':pixels(BUN/'proof/f',A/'proof/bun'),
        'trial1_head':pixels(J6/'audit/proof/aj6_core_j1c',A/'proof/trial1')
    })
