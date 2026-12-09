"""Pixel comparison across the nine canonical and nine sheet cameras."""
import json
from pathlib import Path
from pixel_proof_d import read, mask

def compare(cameras, directory, output, sheet):
    result={}
    for shot in json.load(open(cameras))[1:]:
        name=shot['name']
        base=read(directory+'/g',name)
        jacket=read(directory+'/g_aj6',name)
        diff=(base!=jacket).any(2)
        collar=956 if sheet and name.startswith('head_') else 700
        counts=dict(above_collar=int(diff[:collar].sum()),full=int(diff.sum()))
        if sheet: counts['hair_or_pencil']=int((diff & mask(base,read('renders/id_g',name))).sum())
        result[name]=counts
    Path(output).write_text(json.dumps(result,indent=2))
    assert all(r['above_collar']==r.get('hair_or_pencil',0)==0 for r in result.values())
    return result

if __name__=='__main__':
    compare('out/canon.json','proof','out/jacket_g.json',False)
    if Path('renders/g_aj6/rear34_r.png').is_file():
        compare('out/shots.json','renders','out/jacket_sheet_g.json',True)
