# r24/mk.py : r24 lead build of Astra w9 item-14 candidates on r23x1 (pattern r23/mk.py). One combined runtime (aw9final eye.patch + aw9_shut.bin on a
# copy of live godot, hash-checked both ways = Astra's select.py/rebuild.py) at r24/r24s/godot; per-tag looks = r23x1 look + chosen look_delta.json(s).
# Tags: r24b=r23x1 copy, r24r=aw9reg r24l=aw9lidlocal r24m=aw9rim r24f=all three. GLB copied, shots/expr/base/fit symlinked to r23x1.
# Usage (from work/max_r1): .venv/bin/python r24/mk.py runtime | TAG [aw9x ...]
import sys, json, hashlib, shutil, subprocess, re
from pathlib import Path
R = Path('tmp/astra_w9/recipe').resolve(); B = Path('build')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p): return json.loads(Path(p).read_text())
if sys.argv[1] == 'runtime':
    for k, h in rd(R / 'base_runtime.json').items(): assert sha(Path('godot') / k) == h, k
    prj = Path('r24/r24s/godot'); assert not prj.exists()
    shutil.copytree('godot', prj, ignore=shutil.ignore_patterns('.godot'))
    subprocess.run(['patch', '--batch', '--fuzz=0', '-p1', '-d', str(prj), '-i', str(R / 'aw9final/eye.patch')], check=True)
    for k in rd(R / 'aw9final/assets.json'): shutil.copy2(R / 'assets' / k, prj / k)
    for k, h in rd(R / 'aw9final/runtime.json').items(): assert sha(prj / k) == h, k
    print('runtime ok', prj); sys.exit()
tag, parts = sys.argv[1], sys.argv[2:]
assert re.fullmatch('r24[a-z0-9]+', tag) and set(parts) <= {'aw9reg', 'aw9lidlocal', 'aw9rim'}
assert not list(B.glob(tag + '.*')) and not list(B.glob(tag + '_*')), 'tag exists'
look = rd(B / 'r23x1_look.json')
for t in parts:
    for m, d in rd(R / t / 'look_delta.json').items(): look[m].update(d)
(B / f'{tag}_look.json').write_text(json.dumps(look, indent=1) + '\n')
shutil.copyfile(B / 'r23x1.glb', B / f'{tag}.glb')
for s in ('_shots.json', '_expr_shots.json', '_base.npz', '_fit.npz'): (B / (tag + s)).symlink_to('r23x1' + s)
ref = 'aw9final' if len(parts) == 3 else parts[0] if len(parts) == 1 else None
if not parts: assert sha(B / f'{tag}_look.json') == sha(B / 'r23x1_look.json'); print(tag, 'look == r23x1')
elif ref:
    for s, h in rd(R / ref / 'build_hashes.json').items(): assert sha(B / (tag + s)) == h, (ref, s)
    print(tag, parts, 'look + 6 assets match Astra', ref)
else:
    print(tag, parts, 'look', sha(B / f'{tag}_look.json')[:12])
