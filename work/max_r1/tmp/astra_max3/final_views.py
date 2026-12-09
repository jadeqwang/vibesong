"""Render the 20 original playing shots in one yield, then route native PNGs to their review folders."""
import subprocess,json,os,shutil
from pathlib import Path
from PIL import Image
tag='am59';root=Path('audit')/tag;groups={}
for m in ('match','eyes','detail'):
    groups[m]=json.loads(Path(f'audit/{tag}_{m}.json').read_text())
shots=[s for group in groups.values() for s in group]
assert len({s['name'] for s in shots})==len(shots)==20
Path('audit/am59_native.json').write_text(json.dumps(shots))
subprocess.run(['./render.sh',tag,'native'],check=True)
for mode,group in groups.items():
    dest=root/mode;dest.mkdir(exist_ok=True)
    for s in group:
        f=root/'native'/(s['name']+'.png')
        with Image.open(f) as im:assert list(im.size)==s['res']
        shutil.copy2(f,dest/f.name)
