# r27/mk.py : r27 lead build of Astra w12 item-17 candidates on r26x1 (pattern r26/mk.py). One combined runtime (aw12final eye.patch + aw12_bridge*.bin on a
# copy of live godot, hash-checked both ways = Astra's rebuild.py) at r27/r27s/godot; per-tag looks = r26x1 look + chosen look_delta.json(s).
# Tags: r27b/r27bs=r26x1 copy, r27o=aw12occ r27v=aw12sliver r27e=aw12final(both). GLB copied, shots/expr/base/fit symlinked to r26x1 (-> r25x1).
# Usage (from work/max_r1): .venv/bin/python r27/mk.py runtime | TAG [aw12x ...]
import sys, json, hashlib, shutil, subprocess, re
from pathlib import Path
R = Path('tmp/astra_w12/recipe').resolve(); B = Path('build'); P2 = ('aw12occ', 'aw12sliver')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p): return json.loads(Path(p).read_text())
def tree(root): return {str(p.relative_to(root)): sha(p) for p in Path(root).rglob('*') if p.is_file() and '.godot' not in p.parts}
if sys.argv[1] == 'runtime':
    assert tree('godot') == rd(R / 'base_runtime.json'), 'live godot != Astra base (r26x1 runtime)'
    prj = Path('r27/r27s/godot'); assert not prj.exists()
    shutil.copytree('godot', prj, ignore=shutil.ignore_patterns('.godot'))
    subprocess.run(['patch', '--batch', '--fuzz=0', '-p1', '-d', str(prj), '-i', str(R / 'aw12final/eye.patch')], check=True)
    for k in rd(R / 'aw12final/assets.json'): shutil.copy2(R / 'assets' / k, prj / k)
    assert tree(prj) == rd(R / 'aw12final/runtime.json'), 'runtime differs from aw12final'
    print('runtime ok', prj); sys.exit()
tag, parts = sys.argv[1], sys.argv[2:]
assert re.fullmatch('r27[a-z0-9]+', tag) and set(parts) <= set(P2)
assert not list(B.glob(tag + '.*')) and not list(B.glob(tag + '_*')), 'tag exists'
look = rd(B / 'r26x1_look.json')
for t in P2:  # = select.py application order
    if t in parts:
        for m, d in rd(R / t / 'look_delta.json').items(): look[m].update(d)
(B / f'{tag}_look.json').write_text(json.dumps(look, indent=1) + '\n')
shutil.copyfile(B / 'r26x1.glb', B / f'{tag}.glb')
for s in ('_shots.json', '_expr_shots.json', '_base.npz', '_fit.npz'): (B / (tag + s)).symlink_to('r26x1' + s)
ref = 'aw12final' if len(parts) == 2 else parts[0] if parts else None
if not parts: assert sha(B / f'{tag}_look.json') == sha(B / 'r26x1_look.json'); print(tag, 'look == r26x1')
else:
    for s, h in rd(R / ref / 'build_hashes.json').items(): assert sha(B / (tag + s)) == h, (ref, s)
    print(tag, parts, 'look + 6 assets match Astra', ref)
