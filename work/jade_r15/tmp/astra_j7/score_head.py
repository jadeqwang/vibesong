"""Run Opus's canonical scorer in an isolated directory, including its garment mask path."""
from pathlib import Path
import os
import sys
import cv2
import numpy as np
here=Path(__file__).resolve().parent
opus=here.parent/'opus_j5'
def cloth_mask(id_render):
    b,g,r=cv2.split(id_render.astype(np.int32))
    mask=(b+r)//2-g > 60
    return cv2.dilate(mask.astype('uint8'),np.ones((3,3),np.uint8)).astype(bool)
os.environ['NORENDER']='1'
src=(opus/'tools/proof.py').read_text().replace(str(opus),str(here))
exec(compile(src,str(opus/'tools/proof.py'),'exec'))
