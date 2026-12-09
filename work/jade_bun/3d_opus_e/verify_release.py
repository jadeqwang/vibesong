"""Check release files, accepted score counts, pixel gates and judge controls."""
from pathlib import Path
from PIL import Image
import json
import subprocess,sys
from lib3d import VIEWS

def read(path):
    return json.loads(Path(path).read_text())

for tag,expected in [('d',32),('d_masked',39),('d_aj6',32),('d_aj6_masked',39)]:
    scores=subprocess.check_output([sys.executable,'cells.py',f'proof/{tag}/scores.json'],text=True)
    assert scores.startswith(f'CELLS {expected}/39 '),scores

pixels=read('out/pixels_d.json')
assert len(pixels)==18 and all(v==0 for r in pixels.values() for k,v in r.items() if k.startswith('outside_'))
assert all(r['changed_vs_c']==r['changed_vs_pin']==0 for r in read('out/eyes_d.json').values())
for f in ['out/jacket.json','out/jacket_sheet.json']:
    checks=read(f)
    assert len(checks)==9 and all(r['above_collar']==r.get('hair_or_pencil',0)==0 for r in checks.values())

keys=read('out/judges/key.json');votes=read('out/judges/votes.json')['raw']
count=0
for row,a in keys['1'].items():
    b=keys['2'][row]; assert a['view']==b['view'] and a['left']==b['right'] and a['right']==b['left']
    if a['left']==a['right']:
        assert votes['1'][row]==votes['2'][row]=='SAME';count+=2
assert count==4

art=Path('../../../assets/concepts/jade_turn_r2_bun/3d_d')
assert len(list(art.glob('head_*.png')))==9
for name in VIEWS+['rear34_l','rear34_r']:
    out=name if name.startswith('head_') else 'head_'+name
    assert (art/(out+'.png')).read_bytes()==Path('renders/d_aj6',name+'.png').read_bytes()
with Image.open(art/'sheet.jpg') as d, Image.open(art.parent/'3d_c/sheet.jpg') as c:
    assert d.size==c.size==(2048,2720)

fit=read('out/fit_d.json')
for r in fit.values():
    assert 8<r['tip_out_mm']<45 and 45<r['first_mm']<130 and r['knot_span_mm']>40
    assert r['back_occlusion']>=.85 and r['crossing_hidden'] and r['axis_skull_clear_mm']>=13
rp=read('phys/out.json')['placed_mm']
assert min(rp['pink-head'],rp['blue-head'],rp['pink-blue'])>0 and max(rp['pink-hair'],rp['blue-hair'])<0
print('Verified two GLB mesh audits, four scorer runs, 18 c pixel gates, both jacket camera sets, nine published frames, the sheet and four blind controls.')
