"""Maximum crown-to-knot notch relative to a fixed chord in each profile."""
import json
import numpy as np
from pathlib import Path
from lib3d import cams, raster
models={
    'b':'../3d_astra/out/hair_final.npz', 'd':'../3d_astra_d/out/hair_d.npz',
    'f':'../3d_astra_f/out/hair_f.npz', 'h':'out/hair_h.npz',
}
result={}
for side in ('l','r'):
    view='head_profile_'+side
    stations=np.linspace(-.012,-.105,19)
    xyz=np.c_[np.zeros_like(stations),np.full_like(stations,1.64),stations]
    cols=cams.cam(view).project(xyz)[0][:,0].astype(int)
    result[view]={'sample_cols':cols.tolist()}
    for name,path in models.items():
        h=np.load(path); silhouette=raster([(h['V'],h['F'],1)],view)
        strip=silhouette[:,cols]
        assert np.all(strip.any(axis=0))
        heights=strip.argmax(axis=0)
        chord=np.interp(cols,sorted([cols[0],cols[-1]]),heights[[0,-1]] if cols[0]<cols[-1] else heights[[-1,0]])
        result[view][name]={'top_rows':heights.tolist(),'maximum_dip_px':round(float(np.max(heights-chord)),1)}
Path('out/profile_curve.json').write_text(json.dumps(result,indent=2))
