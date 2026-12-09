"""Check both dark irises on the established transects through the local gaze sweep."""
import json
from PIL import Image
from pathlib import Path
from measurements import fingerboard_eyes
root=Path('audit/am59/gaze_hold')
result={}
for p in sorted(root.glob('step_*_view_-16.png')):
    result[p.stem]=fingerboard_eyes(Image.open(p),False)
assert len(result)==5
Path('audit/am59_gaze.json').write_text(json.dumps(result,indent=1))
print(result)
