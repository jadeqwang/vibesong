#!/usr/bin/env python3
"""pair.py OUT IMG... : side-by-side crops (y 100-1000) for quick review."""
import sys
from PIL import Image
ims = [Image.open(f).convert("RGB") for f in sys.argv[2:]]
ims = [im.crop((0, 100, 1024, 1000)) if im.size == (1024, 1280) else im.crop((0, 228, 1024, 1128)) for im in ims]
W = Image.new("RGB", (512 * len(ims), 450), "white")
for i, im in enumerate(ims): W.paste(im.resize((512, 450)), (512 * i, 0))
W.save(sys.argv[1], quality=90)
