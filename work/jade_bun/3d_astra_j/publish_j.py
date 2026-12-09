"""Publish the nine release renders and regenerate the standard v5 turnaround sheet."""
from pathlib import Path
from shutil import copyfile
import hashlib,json,sys,subprocess
from PIL import Image
from lib3d import VIEWS
dest=Path('../../../assets/concepts/jade_turn_r2_bun/3d_j')
dest.mkdir(exist_ok=True)
src=Path('renders/j_aj7')
files={}
for view in VIEWS+['rear34_l','rear34_r']:
    name=view if view.startswith('head_') else 'head_'+view
    out=dest/(name+'.png')
    copyfile(src/(view+'.png'),out)
    with Image.open(out) as im:
        assert im.size==(1024,1024 if view.startswith('rear') else 1280)
    files[out.name]=hashlib.sha256(out.read_bytes()).hexdigest()
subprocess.run([sys.executable,'../3d_opus_i/review_sheet.py',str(src),str(dest/'sheet.jpg')],check=True)
with Image.open(dest/'sheet.jpg') as im:
    assert im.size==(2048,2720)
files['sheet.jpg']=hashlib.sha256((dest/'sheet.jpg').read_bytes()).hexdigest()
Path('out/published.json').write_text(json.dumps(files,indent=2))
