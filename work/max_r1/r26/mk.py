# r26/mk.py : r26 lead build of Astra w11 item-16 candidates on r25x1 (pattern r25/mk.py). One combined runtime (aw11final eye.patch + aw11_lids.bin on a
# copy of live godot, hash-checked both ways = Astra's select.py/rebuild.py) at r26/r26s/godot; per-tag looks = r25x1 look + chosen look_delta.json(s).
# Tags: r26b/r26bs=r25x1 copy, r26f=aw11far r26a=aw11arc r26t=aw11taper r26k=aw11skin r26e=all four. GLB copied, shots/expr/base/fit symlinked to r25x1.
# Usage (from work/max_r1): .venv/bin/python r26/mk.py runtime | TAG [aw11x ...]
import sys, json, hashlib, shutil, subprocess, re
from pathlib import Path
R = Path('tmp/astra_w11/recipe').resolve(); B = Path('build'); P4 = ('aw11far', 'aw11arc', 'aw11taper', 'aw11skin')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p): return json.loads(Path(p).read_text())
if sys.argv[1] == 'runtime':
    for k, h in rd(R / 'base_runtime.json').items(): assert sha(Path('godot') / k) == h, k
    prj = Path('r26/r26s/godot'); assert not prj.exists()
    shutil.copytree('godot', prj, ignore=shutil.ignore_patterns('.godot'))
    subprocess.run(['patch', '--batch', '--fuzz=0', '-p1', '-d', str(prj), '-i', str(R / 'aw11final/eye.patch')], check=True)
    for k in rd(R / 'aw11final/assets.json'): shutil.copy2(R / 'assets' / k, prj / k)
    for k, h in rd(R / 'aw11final/runtime.json').items(): assert sha(prj / k) == h, k
    print('runtime ok', prj); sys.exit()
tag, parts = sys.argv[1], sys.argv[2:]
assert re.fullmatch('r26[a-z0-9]+', tag) and set(parts) <= set(P4)
assert not list(B.glob(tag + '.*')) and not list(B.glob(tag + '_*')), 'tag exists'
look = rd(B / 'r25x1_look.json')
for t in ('aw11far', 'aw11arc', 'aw11skin', 'aw11taper'):  # = select.py application order (JSON key order)
    if t in parts:
        for m, d in rd(R / t / 'look_delta.json').items(): look[m].update(d)
(B / f'{tag}_look.json').write_text(json.dumps(look, indent=1) + '\n')
shutil.copyfile(B / 'r25x1.glb', B / f'{tag}.glb')
for s in ('_shots.json', '_expr_shots.json', '_base.npz', '_fit.npz'): (B / (tag + s)).symlink_to('r25x1' + s)
ref = 'aw11final' if len(parts) == 4 else parts[0] if len(parts) == 1 else None
if not parts: assert sha(B / f'{tag}_look.json') == sha(B / 'r25x1_look.json'); print(tag, 'look == r25x1')
elif ref:
    for s, h in rd(R / ref / 'build_hashes.json').items(): assert sha(B / (tag + s)) == h, (ref, s)
    print(tag, parts, 'look + 6 assets match Astra', ref)
else:
    print(tag, parts, 'look', sha(B / f'{tag}_look.json')[:12])
