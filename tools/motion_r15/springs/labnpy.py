import numpy as np, sys, json
for h in ['jade','max','charlie','charlie_nohat']:
    m=json.load(open(f'/home/jade/Documents/vibesong/engine/assets/cast_r10/{h}.json')); p=[q for q in m['parts'] if q['name']=='head'][0]
    nx,ny,nz=p['dims']; l=np.fromfile(f'lab_{h}.u8',np.uint8).reshape(nz,ny,nx).transpose(2,1,0); np.save(f'lab_{h}.npy',l)
