"""Verify all named PNGs in a frozen renderer group have their requested dimensions."""
import json,sys
from pathlib import Path
import cv2
shots=json.load(open(sys.argv[1]))
for shot in shots:
    f=Path(sys.argv[2])/(shot['name']+'.png')
    if not f.exists():sys.exit(1)
    img=cv2.imread(str(f))
    size=shot.get('size',shot.get('res',[960,960]))
    if img is None or img.shape[:2]!=tuple(reversed(size)):sys.exit(1)
