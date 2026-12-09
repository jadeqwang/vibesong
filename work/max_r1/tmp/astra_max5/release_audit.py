"""Collect authoritative scorer output and image differences for all reviewed GLBs."""
import json,subprocess,sys
from pathlib import Path
from PIL import Image
out={}
for tag,base in [('om42a_check','om42a'),('am60','am59'),('am61','om42a'),('am61g','am59'),('am62','om42a'),('am62g','am59'),('am63','om42a'),('am63g','am59')]:
    root=Path('audit')
    row=dict(base=base)
    for mode in ('raw','masked'):
        score=subprocess.check_output([sys.executable,'../collab_clothes/audit/xmc_cells.py',root/'canonical'/tag/(mode+'.json')],text=True).strip()
        assert score=='CELLS 39/39 []',(tag,mode,score)
        row[mode]=score
    px=json.loads((root/(tag+'_canonical_pixels.json')).read_text())
    assert len(px)==13
    row['canonical_views']=len(px)
    row['above_either_collar_px']=sum(max(v['above']) for v in px.values())
    assert row['above_either_collar_px']==0
    out[tag]=row
assert Image.open('am_jade_sheet.jpg').size==(2176,3416)
Path('audit/release_gates.json').write_text(json.dumps(out,indent=1)+'\n')
