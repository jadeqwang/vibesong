"""Supersample the two original eye cameras with their full, fixed frusta."""
import json,sys
from pathlib import Path

def shots(tag):
    src=json.loads(Path(f'audit/{tag}_eyes.json').read_text())[:2]
    out=[dict(s,name=f"eye_{s['yaw']}_{k}x",res=[640*k,360*k]) for s in src for k in [2,4]]
    Path(f'audit/{tag}_detail.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':shots(sys.argv[1])
