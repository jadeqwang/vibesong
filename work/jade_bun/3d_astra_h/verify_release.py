"""Check the published images, blinded inputs and release gates against this build."""
import hashlib
import json
from pathlib import Path
from PIL import Image
from lib3d import VIEWS
def load(path): return json.loads(Path(path).read_text())
def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
pub=Path('../../../assets/concepts/jade_turn_r2_bun/3d_h')
view_names=VIEWS+['rear34_l','rear34_r']
hashes={}
for view in view_names:
    name=view if view.startswith('head_') else 'head_'+view
    dest=pub/(name+'.png')
    hashes[name]=digest(dest)
    assert hashes[name]==digest(Path('renders/h_aj6')/(view+'.png'))
    with Image.open(dest) as im: assert im.size==(1024,1024 if view.startswith('rear') else 1280)
with Image.open(pub/'sheet.jpg') as im: assert im.size==(2048,2720)
pixels=load('out/pixels_aj6.json')
assert len(pixels)==18 and all(v['outside_hair_and_pencils']==0 for v in pixels.values())
for tag in ['h','h_aj6']:
    assert all(v['changed_vs_f']==v['changed_vs_pin']==0 for v in load('out/eyes_'+tag+'.json').values())
for file in ['out/jacket_h.json','out/jacket_sheet_h.json']:
    assert all(v['above_collar']==v.get('hair_or_pencil',0)==0 for v in load(file).values())
fit=load('out/fit_h.json'); tips=load('out/tips.json'); core=load('out/core_fit.json')
phys=load('phys/out.json')['placed_mm']
for col in ['pink','blue']:
    a=fit[col]
    assert 45<a['first_mm']<130 and 8<a['tip_out_mm']<45 and a['span_mm']>70
    assert a['back_occlusion']==1 and a['crossing_hidden'] and core[col]['crossing_inside_closed_core']
    assert tips[col]['tip_y']>tips[col]['exit_y'] and not tips[col]['hair_blocks_tip_from_back']
    assert phys[col+'-head']>=6 and phys[col+'-hair']<0
assert core['watertight'] and phys['pink-blue']>=2
j=Path('out/judges')
key=load(j/'key.json')
for code,row in key['1'].items():
    other=key['2'][code]
    assert (row['left'],row['right'],row['view'])==(other['right'],other['left'],other['view'])
for code,expected in load(j/'control_sha256.json').items():
    assert expected==digest(j/'controls'/code/'left.png')==digest(j/'controls'/code/'right.png')
Path('out/release.sha256').write_text(''.join(f'{digest(p)}  {p}\n' for p in sorted(Path('build').glob('*bun3d_h*.glb'))))
Path('out/published.json').write_text(json.dumps(hashes,indent=2))
