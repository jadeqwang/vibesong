"""Splice a regenerated jacket texture into a GLB. usage oj_patch.py IN.glb TEX.png OUT.glb"""
import sys,cv2
from splice import Splice,png_bytes
s=Splice(sys.argv[1]);s.replace_image('JadeJacket2_tex',png_bytes(cv2.imread(sys.argv[2])));s.save(sys.argv[3])
