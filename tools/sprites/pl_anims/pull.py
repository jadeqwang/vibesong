"""Download a PixelLab character ZIP into assets/sprites/pixellab/<folder>/ (same layout as the existing heroes) and
build contact sheets in previews/. usage: pull.py <character_id> <folder> [anim ...]   (sheets for the named anims, or all)"""
import sys, os, io, zipfile, urllib.request, json, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sheet import sheet
cid, folder = sys.argv[1:3]; want = sys.argv[3:]
root = 'assets/sprites/pixellab'; dst = f'{root}/{folder}'
data = urllib.request.urlopen(urllib.request.Request(f'https://api.pixellab.ai/mcp/characters/{cid}/download', headers={'User-Agent': 'curl/8'})).read()
z = zipfile.ZipFile(io.BytesIO(data))
for n in z.namelist():
    if n.endswith('/') or '..' in n or n.startswith('/'): continue
    if not (n.endswith('.png') or n.endswith('.json') or n.endswith('.txt')): continue
    p = os.path.join(dst, n); os.makedirs(os.path.dirname(p) or dst, exist_ok=True)
    # never overwrite locally fixed frames: marker file _fixed.txt in the direction folder
    if os.path.exists(os.path.join(os.path.dirname(p), '_fixed.txt')): continue
    open(p, 'wb').write(z.read(n))
for st in sorted(os.listdir(dst)):
    ad = f'{dst}/{st}/animations'
    if not os.path.isdir(ad): continue
    for a in sorted(os.listdir(ad)):
        if want and a not in want: continue
        for d in sorted(os.listdir(f'{ad}/{a}')):
            fr = sorted(glob.glob(f'{ad}/{a}/{d}/frame_*.png'))
            if fr:
                out = f'{root}/previews/{folder}_{st}_{a}_{d}.png' if st != 'Idle' else f'{root}/previews/{folder}_{a}_{d}.png'
                print(out, len(fr), sheet(fr, out, 4, cols=min(len(fr), 9)))
