"""Mark the left sleeve UV tile on an audit copy to measure the visible local sleeve width."""
import sys
from panels import *
from splice import Splice, decode,png_bytes
from sleeve import IMAGE
g=Splice(sys.argv[1]);im=decode(g.image_bytes(IMAGE));im[1022:2046,2:1022]=[0,255,0];g.replace_image(IMAGE,png_bytes(im));g.save(sys.argv[2])
