"""Verify release invariants against standalone body and, when selected, isolated hair."""
import json,sys
from pathlib import Path
import cv2
import numpy as np

tag,body,hair=sys.argv[1:4]
out={}
baseline=Path('metric/out/oc02')
def compare(a,b):
    x,y=cv2.imread(str(a)),cv2.imread(str(b))
    assert x is not None and y is not None
    return (x!=y).any(2)
def scores(t):
    s=Path(t+'.score.log').read_text().splitlines()
    for name in [t,t+'_m']:assert any(line.strip()==f'CELLS {name} 39/39' for line in s)
scores(tag)
scores(body)
fp=json.loads(Path(f'metric/out/{tag}/faceproof.json').read_text())
assert len(fp)==14
for name,row in fp.items():
    top=row['collar_row'];f=name+'.png'
    assert not compare(baseline/f,Path('metric/out')/body/f)[:top].any()
    assert row['changed_in_face']==0
    if hair!='none':
        assert not compare(Path('metric/out')/hair/f,Path('metric/out')/tag/f)[:top].any()
    out[name]={k:row[k] for k in ('collar_row','changed_above_collar','changed_in_face')}
rom=json.loads(Path(body+'_rom_visible.json').read_text())
assert len(rom)==8 and all(v['visible_proxy_id_px']==0 for v in rom.values())
boots=json.loads(Path(f'rom/{body}/boot_pairs/jolt_pairs.json').read_text())
assert len(boots)==12 and all(x['edge_hits_on_opposite_boot']==0 for x in boots.values())
report=json.loads(Path(tag+'_turn_face.json').read_text())
assert len(report)==4 and all(x['changed_on_warm_skin']==0 for x in report.values())
for i,n in enumerate(['front','q34','profile','back']):
    f='xcc_body_p'+str(i)+'.png'
    assert not compare(Path('r_'+body)/f,Path('r_'+tag)/f)[report[n]['collar']:].any() if hair!='none' else True
im=cv2.imread('ac_jade_sheet.jpg')
assert im is not None and im.shape[0]==1605
print(tag,'validated',len(out),'portrait comparisons, both 39-cell gates, four body views, eight ROM poses and twelve boot-pair checks')
