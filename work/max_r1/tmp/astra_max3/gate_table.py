"""Tabulate the canonical scorer and both above-collar comparisons for every candidate."""
from pathlib import Path
import subprocess,json,sys
def totals(tag):
    result={}
    for mode in ('raw','masked'):
        path=Path(f'audit/canonical/{tag}/{mode}.json')
        value=subprocess.check_output([sys.executable,'../collab_clothes/audit/xmc_cells.py',str(path)],text=True).strip()
        result[mode]=value;assert value=='CELLS 39/39 []',tag
    rows=json.loads(Path(f'audit/{tag}_canonical_pixels.json').read_text())
    result['views']=len(rows);result['max_above_either_collar']=max(max(r['above']) for r in rows.values())
    assert len(rows)==13 and result['max_above_either_collar']==0
    return result
table={t:totals(t) for t in sys.argv[1:]}
Path('audit/gates.json').write_text(json.dumps(table,indent=1))
print('All canonical gates passed for',*table)
