"""Collect canonical primary cells and their actual failed fields for the report."""
import ast
import json
import re
import subprocess
import sys
from review import write_json
from release_audit import A,BUN,J6,j6

paths={p:A/'proof'/p/'scores.json' for p in (
    'core','core_masked','bun','bun_masked','bun_start_masked','bun_accessory_masked','trial1','trial1_masked')}
paths.update(j6_start=J6/'audit/proof/aj6_core_j1c/scores.json',
             j6_start_masked=J6/'audit/proof/aj6_core_j1c_masked/scores.json',
             bun_start=BUN/'proof/f/scores.json',
             bun_start_accessory_masked=BUN/'proof/f_masked/scores.json')
data={}
for name,path in paths.items():
    cells=subprocess.check_output([sys.executable,str(j6.OPUS/'tools/cells.py'),str(path)],text=True)
    ok,total,fails=re.fullmatch(r'CELLS (\d+)/(\d+) (.*)\n',cells).groups()
    data[name]={'passed':int(ok),'total':int(total),'failed_fields':ast.literal_eval(fails)}
write_json(A/'gates.json',data)
