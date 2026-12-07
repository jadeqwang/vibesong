"""Make shaders/xcc_mask_<name>.gdshader from a viewer shader: same uniforms + xcc_hide_mask (white = discard) + xcc_hide_all."""
import sys, re
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
s = s.replace('void fragment() {', 'uniform sampler2D xcc_hide_mask : filter_nearest, repeat_disable;\nuniform bool xcc_hide_all = false;\nvoid fragment() {\n\tif (xcc_hide_all || texture(xcc_hide_mask, UV).r > 0.5) { discard; }', 1)
open(dst, 'w').write(s)
