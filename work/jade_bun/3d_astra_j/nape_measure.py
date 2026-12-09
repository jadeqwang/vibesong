"""Measure the central rear hairline on the same cameras and pixel columns for each release."""
from pathlib import Path
import json
import numpy as np
from scipy.ndimage import median_filter
from lib3d import GLB, CORE, load_mesh, raster
bv,bf=load_mesh(GLB(CORE),'Body')
bf=bf[bv[bf][:,:,1].min(1)>1.26]
data={}
for name,path in [('b','../3d_astra/out/hair_final.npz'),('i','../3d_opus_i/out/hair_i.npz'),('j','out/hair_j.npz')]:
    h=np.load(path)
    v,f=h['V'],h['F']
    posterior=f[(v[f,2].mean(1)<-.018)&(v[f,1].mean(1)<1.50)]
    image=raster([(bv,bf,1),(v,posterior,2)],'head_back')
    cols=np.arange(411,614)
    bottom=np.max(np.where(image[:,cols]==2,np.arange(image.shape[0])[:,None],0),axis=0)
    diff=bottom-median_filter(bottom,size=31,mode='nearest')
    data[name]=dict(x_range=[int(cols[0]),int(cols[-1])],median_bottom_y_px=float(np.median(bottom)),
        max_bottom_y_px=int(bottom.max()),mean_absolute_residual_px=round(float(abs(diff).mean()),2),
        downward_spike_over_8_px_columns=int((diff>8).sum()))
Path('out/nape_contour.json').write_text(json.dumps(data,indent=2))
