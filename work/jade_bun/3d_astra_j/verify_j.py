"""Check the face, jacket, posed pencils, published views and blind protocol before release."""
from pathlib import Path
import json,hashlib
from PIL import Image

def load(p):return json.loads(Path(p).read_text())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

pub=Path('../../../assets/concepts/jade_turn_r2_bun/3d_j')
for name,sha in load('out/published.json').items():
    assert digest(pub/name)==sha
    if name.endswith('.png'):
        original=name.removeprefix('head_') if 'rear34' in name else name
        assert sha==digest(Path('renders/j_aj7',original))
for tag in ('j','j_aj7'):
    pixels=load('out/pixels_'+tag+'.json')
    assert len(pixels)==18 and all(v['outside_accessories']==0 for v in pixels.values())
    assert all(v['vs_i']==v['vs_pin']==0 for v in load('out/eyes.json')[tag].values())
for item in load('out/jacket.json').values():
    assert item['above_collar']==item['new_overlap_vs_i']==0
p=load('out/fit_j.json'); rapier=load('phys/out.json')['placed_mm']
core=load('out/core_fit_j.json')
assert core['watertight'] and rapier['pink-blue']>=2
for col in ['pink','blue']:
    r=p[col]
    assert 45<r['first_mm']<130 and 16<r['tip_out_mm']<45 and r['span_mm']>70
    assert core[col]['crossing_inside_closed_core'] and r['crossing_hidden'] and r['back_occlusion']==1
    assert not load('out/tips_j.json')[col]['hair_blocks_tip_from_back']
    assert rapier[col+'-head']>=6 and rapier[col+'-hair']<0
j=Path('out/judges')
key=load(j/'key.json')
controls=load(j/'control_sha256.json')
for code,k in key['1'].items():
    other=key['2'][code]
    assert (k['view'],k['left'],k['right'])==(other['view'],other['right'],other['left'])
    for reader in ('1','2'):
        assert load(j/f'votes{reader}.json')[code]['vote'] in ('LEFT','RIGHT','EQUAL','SAME')
for row,sha in controls.items():
    assert digest(j/'controls'/row/'left.png')==digest(j/'controls'/row/'right.png')==sha
    for reader in [1,2]:
        n=int(row[1:])-1
        with Image.open(j/f'reader{reader}'/f'panel_{n//3+1:02d}.png') as im:
            y=(n%3)*334+30
            assert im.crop((0,y,382,y+304)).tobytes()==im.crop((764,y,1146,y+304)).tobytes()
Path('out/release.sha256').write_text(''.join(f'{digest(p)}  {p}\n' for p in sorted(Path('build').glob('*bun3d_j*.glb'))))
print('Checked 36 pixel comparisons, eye zones, jacket, c2, Rapier, nine published views and both ballot assignments.')
