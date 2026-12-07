# collab_ear/probe.py TAG OUT "names,comma" [lookx=JSON] [glb=PATH] : re-render a subset of sh_orbit shots (1280) with look overrides, via gpu gate + isolated godot.
import sys, os, json, glob, subprocess
D = os.path.dirname(os.path.abspath(__file__)); W = '/home/jade/Documents/vibesong/work/max_r1'
TAG, OUT, NAMES = sys.argv[1:4]; A = dict(a.split('=', 1) for a in sys.argv[4:] if '=' in a)
os.makedirs(OUT, exist_ok=True)
allsh = {}
for j in sorted(glob.glob(f'{D}/sh_orbit/b*.json')):
    for s in json.load(open(j)): allsh[s['name']] = s
zs = [allsh[n] for n in NAMES.split(',')]
LOOK = f'{W}/build/{TAG}_look.json'
lk = json.load(open(A.get('look', LOOK)))
if A.get('lookx'):
    for k, v in json.loads(A['lookx']).items(): lk[k] = dict(lk.get(k, {}), **v)
json.dump(lk, open(f'{OUT}/_look.json', 'w'))
json.dump([dict(zs[0], name='zz_settle')] + zs, open(f'{OUT}/_shots.json', 'w'), indent=1)
GLB = A.get('glb', f'{W}/build/{TAG}.glb')
subprocess.run(['/home/jade/Documents/vibesong/tools/collab/gpu_yield.sh', f'{D}/godot/render.sh', GLB, f'{OUT}/_shots.json', OUT, f'{OUT}/_look.json'], check=True)
try: os.remove(f'{OUT}/zz_settle.png')
except FileNotFoundError: pass
