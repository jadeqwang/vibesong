"""Audit the actual jacketed deliverable against its starting GLB in all 18 frames."""
import json
from pathlib import Path
from pixel_proof_d import read, mask

data={}
for folder, views in [('proof','canon'),('renders','shots')]:
    for shot in json.load(open('out/'+views+'.json'))[1:]:
        v=shot['name']; pre='proof_' if folder=='proof' else ''
        old='../3d_opus_e/'+folder+'/e'
        a=read(old+'_aj6',v); b=read(folder+'/f_aj6',v)
        am=mask(read(old,v),read('../3d_opus_e/renders/id_e',pre+v))
        bm=mask(read(folder+'/f',v),read('renders/id_f',pre+v))
        height=956 if folder=='renders' and v.startswith('head_') else 700
        diff=(a!=b).any(2)
        data[pre+v]=dict(changed_above_collar=int(diff[:height].sum()),
                         outside_hair_and_pencils=int((diff&~(am|bm)).sum()))
Path('out/pixels_aj6.json').write_text(json.dumps(data,indent=2))
assert all(v['outside_hair_and_pencils']==0 for v in data.values())
