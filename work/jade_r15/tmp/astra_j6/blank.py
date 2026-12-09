"""Remove the badge from the fitted sleeve for the registered image-difference measurement."""
from panels import *
from splice import *
import sys
g=Splice(sys.argv[1]);im=decode(g.image_bytes('JadeJacket2_tex'))
im[1022:2046,2:1022]=im[1022:2046,1026:2046]
g.replace_image('JadeJacket2_tex',png_bytes(im));g.save(sys.argv[2])
