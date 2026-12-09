"""Blind reference comparisons for the two rear portraits, against oc02 and the selected color tag."""
import sys,json
from pathlib import Path
rows=[]
for candidate in sys.argv[1:]:
    for base in ['oc02','ac4f']:
        rows.append(dict(tag=candidate+'_vs_'+base,name='head_back.png',base='tmp/rear_'+base,source='tmp/rear_'+candidate,view=3,
            ref_file='../../../../assets/concepts/charlie_turn_r1/head_back.png',crop=[315,628,200,825],width=455))
        rows.append(dict(tag=candidate+'_vs_'+base,base='r_'+base,source='r_'+candidate,view=3,crop=[123,217,119,271],width=335))
Path('hair_finalists_spec.json').write_text(json.dumps(rows,indent=1))
