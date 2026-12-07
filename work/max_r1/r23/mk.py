# r23/mk.py : r23 lead build of Astra w8 item-13 candidates on r22x1. One combined runtime (aw8final eye.patch on a copy of live godot,
# hash-checked both ways = Astra's select.py) at r23/r23s/godot; per-tag looks = r22x1 look + chosen look_delta.json(s).
# Tags: r23l=aw8lash r23e=aw8edge r23c=aw8corner r23m=aw8mid r23f=all four. GLB copied, shots/expr/base/fit symlinked to r22x1 (as r22 did).
# Usage (from work/max_r1): .venv/bin/python r23/mk.py runtime | TAG aw8x [aw8y ...]
import sys, json, hashlib, shutil, subprocess, re
from pathlib import Path
R = Path('tmp/astra_w8/recipe').resolve(); B = Path('build')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p): return json.loads(Path(p).read_text())
if sys.argv[1] == 'runtime':
    for k, h in rd(R / 'base_runtime.json').items(): assert sha(Path('godot') / k) == h, k
    prj = Path('r23/r23s/godot'); assert not prj.exists()
    shutil.copytree('godot', prj, ignore=shutil.ignore_patterns('.godot'))
    subprocess.run(['patch', '--batch', '--fuzz=0', '-p1', '-d', str(prj), '-i', str(R / 'aw8final/eye.patch')], check=True)
    for k, h in rd(R / 'aw8final/runtime.json').items(): assert sha(prj / k) == h, k
    print('runtime ok', prj); sys.exit()
tag, parts = sys.argv[1], sys.argv[2:]
assert re.fullmatch('r23[a-z0-9]+', tag) and parts and set(parts) <= {'aw8lash', 'aw8edge', 'aw8corner', 'aw8mid'}
assert not list(B.glob(tag + '.*')) and not list(B.glob(tag + '_*')), 'tag exists'
look = rd(B / 'r22x1_look.json')
for t in parts:
    for m, d in rd(R / t / 'look_delta.json').items(): look[m].update(d)
(B / f'{tag}_look.json').write_text(json.dumps(look, indent=1) + '\n')
shutil.copyfile(B / 'r22x1.glb', B / f'{tag}.glb')
for s in ('_shots.json', '_expr_shots.json', '_base.npz', '_fit.npz'): (B / (tag + s)).symlink_to('r22x1' + s)
ref = 'aw8final' if len(parts) == 4 else parts[0] if len(parts) == 1 else None
if ref:
    for s, h in rd(R / ref / 'build_hashes.json').items(): assert sha(B / (tag + s)) == h, (ref, s)
    print(tag, parts, 'look + 5 assets match Astra', ref)
else:
    print(tag, parts, 'look', sha(B / f'{tag}_look.json')[:12])
