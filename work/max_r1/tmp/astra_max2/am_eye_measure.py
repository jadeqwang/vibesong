"""Measure the dark iris on a canthus-aligned transect in each native eye."""
from pathlib import Path
import json,sys,numpy as np
from PIL import Image
# Endpoints are native-image eye canthi projected to the middle of the exposed
# aperture. Exclude 8% at either end to avoid counting the dark lash junction.
rows={'drawing':[[(1030,148),(1049,149)],[(1067,149),(1080,146)]],
      'model':[[(266,194),(342,204)],[(425,211),(482,184)]]}
tag=sys.argv[1];ims={'drawing':Image.open('../../../../assets/concepts/max_turn_r1/body_guitar.png'),'ag14':Image.open('audit/ag14eyes/eye_-16_0.png'),tag:Image.open(f'audit/{tag}/eyes/eye_-16_0.png')};out={}
for key,im in ims.items():
 a=np.asarray(im.convert('RGB')).astype(float);out[key]=[];draw=key=='drawing';coords=rows['drawing' if draw else 'model']
 for seg in coords:
  # Interpolate in linear pixel coordinates so a 13-pixel drawing eye has no less
  # sampling density than the enlarged engine view. Threshold is in native sRGB.
  ts=np.linspace(.08,.92,1201);p=np.array(seg[0])+ts[:,None]*np.subtract(seg[1],seg[0]);ix=p.astype(int);f=p-ix
  colors=sum(a[ix[:,1]+y,ix[:,0]+x]*((f[:,0] if x else 1-f[:,0])*(f[:,1] if y else 1-f[:,1]))[:,None] for x in [0,1] for y in [0,1])
  dark=colors.max(1)<90;out[key].append(dict(dark_iris_width_pct_of_canthus_span=round(float(dark.mean()*.84*100),1),dark_center_pct_from_left=round(float(ts[dark].mean()*100),1) if dark.any() else None))
Path(sys.argv[2] if len(sys.argv)>2 else 'audit/am_eyes.json').write_text(json.dumps(out,indent=1));print(out)
