"""Publish nine jacket-version views and the relay's v5/render contact sheet."""
from pathlib import Path
from shutil import copyfile
import subprocess,sys
from lib3d import VIEWS
src=Path('renders/h_aj6')
dest=Path('../../../assets/concepts/jade_turn_r2_bun/3d_h')
dest.mkdir(exist_ok=True)
for name in VIEWS+['rear34_l','rear34_r']:
    published=name if name.startswith('head_') else 'head_'+name
    copyfile(src/(name+'.png'),dest/(published+'.png'))
subprocess.run([sys.executable,'review_sheet.py',str(src),str(dest/'sheet.jpg')],check=True)
