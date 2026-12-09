"""Audit the two released meshes against their like-for-like i builds and the canonical pin."""
import json
from pathlib import Path
import cv2
import numpy as np
from pixel_proof_d import read, mask

def save(name,value):
    Path('out',name+'.json').write_text(json.dumps(value,indent=2))

prior=Path('../3d_opus_i')
pixels={'j':{},'j_aj7':{}}
jacket={}
eyes={}
for group, shots in [('renders','shots'),('proof','canon')]:
    for shot in json.loads(Path('out',shots+'.json').read_text())[1:]:
        v=shot['name']
        canonical=group=='proof'
        name=('proof_' if canonical else '')+v
        old=read(prior/group/'i',v)
        new=read(Path(group)/'j',v)
        orig_mask=mask(old,read(prior/'renders/id_i',name))
        new_mask=mask(new,read('renders/id_j',name))
        collar=700 if canonical or v.startswith('rear') else 956
        new_jacket=read(Path(group)/'j_aj7',v)
        jdiff=np.any(new_jacket!=new,axis=2)
        old_jacket=read(prior/group/'i_aj7',v)
        overlap=jdiff&new_mask
        changed_from_i=np.any(new!=old,axis=2)|np.any(new_jacket!=old_jacket,axis=2)
        jacket[name]=dict(above_collar=int(jdiff[:collar].sum()),accessory=int(overlap.sum()),
                          new_overlap_vs_i=int((overlap&changed_from_i).sum()),
                          overlap_coords_yx=np.argwhere(overlap).tolist(),full=int(jdiff.sum()))
        for tag in pixels:
            frame=new if tag=='j' else new_jacket
            previous=old if tag=='j' else old_jacket
            ch=np.any(frame!=previous,axis=2)
            outside=ch&~(orig_mask|new_mask)
            pixels[tag][name]=dict(changed_above_collar=int(ch[:collar].sum()),changed_full=int(ch.sum()),
                                   outside_accessories=int(outside.sum()),outside_coords_yx=np.argwhere(outside)[:20].tolist())
            dest=Path('out','diff_masks_'+tag)
            dest.mkdir(exist_ok=True)
            cv2.imwrite(str(dest/(name+'.png')),ch.astype(np.uint8)*255)
            if canonical:
                pin=read('../3d/proof/oj_core_j1c',v)
                pm=mask(pin,read('../3d_astra/renders/id_pin',name))
                comp=frame.copy()
                restore=(pm|new_mask)&~jdiff if tag=='j_aj7' else pm|new_mask
                comp[restore]=pin[restore]
                dest=Path('proof',tag+'_masked')
                dest.mkdir(exist_ok=True)
                cv2.imwrite(str(dest/(v+'.png')),comp)
                with np.load(prior/'out/eye_zones.npz') as zones:
                    if v in zones:
                        z=zones[v]
                        eyes.setdefault(tag,{})[v]=dict(pixels=int(z.sum()),vs_i=int((z&ch).sum()),
                            vs_pin=int((z&np.any(pin!=frame,axis=2)).sum()))
for tag in pixels:
    save('pixels_'+tag,pixels[tag])
save('eyes',eyes)
save('jacket',jacket)
print('Outside accessory counts:',{tag:sum(view['outside_accessories'] for view in data.values()) for tag,data in pixels.items()})
