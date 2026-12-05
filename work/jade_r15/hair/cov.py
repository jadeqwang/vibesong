import sys; from lib import *
d=sys.argv[1]
print(' '.join(f"{v[5:]} {coverage(f'{d}/{v}.png',v)*100:.1f}" for v in V5))
