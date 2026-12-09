"""Apply the same canonical hair masks to the jacket variant, leaving all jacket pixels in the score."""
from pathlib import Path
import cv2,json
from pixel_proof_d import read,mask
dst=Path('proof/e_aj6_masked'); dst.mkdir(exist_ok=True)
for shot in json.load(open('out/canon.json'))[1:]:
    name=shot['name'];prefix='proof_'+name
    d=read('proof/e',name);j=read('proof/e_aj6',name)
    pin=read('../3d/proof/oj_core_j1c',name)
    accessory=mask(d,read('renders/id_e',prefix))
    restore=accessory|mask(pin,read('../3d_astra/renders/id_pin',prefix))
    # Exclude observed jacket differences from the hair mask, including near-white MSAA samples.
    restore &= (j==d).all(2)
    j[restore]=pin[restore]
    cv2.imwrite(str(dst/(name+'.png')),j)
