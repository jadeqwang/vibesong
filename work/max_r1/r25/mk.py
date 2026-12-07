# r25/mk.py : r25 lead build of Astra w10 item-15 candidates on r24x1 (pattern r24/mk.py). One combined runtime (aw10eyes eye.patch + aw10_lids.bin on a
# copy of live godot, hash-checked both ways = Astra's select.py/rebuild.py) at r25/r25s/godot; per-tag looks = r24x1 look + chosen look_delta.json(s).
# Tags: r25b=r24x1 copy, r25p=aw10partial r25s=aw10shut r25q=aw10profile r25f=aw10far r25e=all four. GLB copied, shots/expr/base/fit symlinked to r24x1.
# Usage (from work/max_r1): .venv/bin/python r25/mk.py runtime | TAG [aw10x ...]
import sys, json, hashlib, shutil, subprocess, re
from pathlib import Path
R = Path('tmp/astra_w10/recipe').resolve(); B = Path('build'); P4 = ('aw10partial', 'aw10shut', 'aw10profile', 'aw10far')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p): return json.loads(Path(p).read_text())
if sys.argv[1] == 'runtime':
    for k, h in rd(R / 'base_runtime.json').items(): assert sha(Path('godot') / k) == h, k
    prj = Path('r25/r25s/godot'); assert not prj.exists()
    shutil.copytree('godot', prj, ignore=shutil.ignore_patterns('.godot'))
    subprocess.run(['patch', '--batch', '--fuzz=0', '-p1', '-d', str(prj), '-i', str(R / 'aw10eyes/eye.patch')], check=True)
    for k in rd(R / 'aw10eyes/assets.json'): shutil.copy2(R / 'assets' / k, prj / k)
    for k, h in rd(R / 'aw10eyes/runtime.json').items(): assert sha(prj / k) == h, k
    # note: Astra's per-tag runtime.json differ (each tag was also rendered on its own patch); like r24 we use the combined runtime with per-tag switches (= select.py)
    print('runtime ok', prj); sys.exit()
tag, parts = sys.argv[1], sys.argv[2:]
assert re.fullmatch('r25[a-z0-9]+', tag) and set(parts) <= set(P4)
assert not list(B.glob(tag + '.*')) and not list(B.glob(tag + '_*')), 'tag exists'
look = rd(B / 'r24x1_look.json')
for t in parts:
    for m, d in rd(R / t / 'look_delta.json').items(): look[m].update(d)
(B / f'{tag}_look.json').write_text(json.dumps(look, indent=1) + '\n')
shutil.copyfile(B / 'r24x1.glb', B / f'{tag}.glb')
for s in ('_shots.json', '_expr_shots.json', '_base.npz', '_fit.npz'): (B / (tag + s)).symlink_to('r24x1' + s)
ref = 'aw10eyes' if len(parts) == 4 else parts[0] if len(parts) == 1 else None
if not parts: assert sha(B / f'{tag}_look.json') == sha(B / 'r24x1_look.json'); print(tag, 'look == r24x1')
elif ref:
    for s, h in rd(R / ref / 'build_hashes.json').items(): assert sha(B / (tag + s)) == h, (ref, s)
    print(tag, parts, 'look + 6 assets match Astra', ref)
else:
    print(tag, parts, 'look', sha(B / f'{tag}_look.json')[:12])
