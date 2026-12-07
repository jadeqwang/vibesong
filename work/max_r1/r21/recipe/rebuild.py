"""Apply the frozen aw6 eye geometry, look and eye runtime to a fresh, isolated Max tag."""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

data = Path(__file__).resolve().parent
work = data.parents[1]
sys.path.insert(0, str(work/'tools'))
from a_glb import Glb

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('base')
parser.add_argument('tag')
parser.add_argument('--project',type=Path,default=work/'godot')
args = parser.parse_args()
if not re.fullmatch('(aw6|r21)[A-Za-z0-9]+',args.tag) or not re.fullmatch('[A-Za-z0-9_-]+',args.base):
    parser.error('use a fresh aw6 output tag and a Max build tag')
build = work/'build'
model_path = build/(args.tag+'.glb')
dest = data.parent/args.tag/'godot'
if dest.exists() or list(build.glob(args.tag+'.*')) or list(build.glob(args.tag+'_*')):
    parser.error('output tag already exists')
b = Glb(build/(args.base+'.glb'))
manifest = json.loads((data/'append.json').read_text())
added = manifest['added']
offset = {k:len(b.g[k])-v for k,v in manifest['counts'].items()}
assert b.g['skins'][0]['joints']==manifest['head_skin'], 'Max head skeleton differs'
assert not {n['name'] for n in added['nodes']}.intersection(n.get('name') for n in b.g['nodes'])
arm = next(n for n in b.g['nodes'] if n.get('name')=='Armature')
for v in added['bufferViews']:
    v['byteOffset'] += len(b.b)-manifest['binary_length']
for v in added['accessors']+added['images']:
    v['bufferView'] += offset['bufferViews']
for t in added['textures']:
    t['source'] += offset['images']
    sampler = manifest['samplers'][t['sampler']]
    if sampler not in b.g['samplers']:
        b.g['samplers'].append(sampler)
    t['sampler'] = b.g['samplers'].index(sampler)
for m in added['materials']:
    m['pbrMetallicRoughness']['baseColorTexture']['index'] += offset['textures']
for mesh in added['meshes']:
    for prim in mesh['primitives']:
        for attrs in [prim['attributes'], *prim.get('targets',[])]:
            for k in attrs:
                attrs[k] += offset['accessors']
        prim['indices'] += offset['accessors']
        prim['material'] += offset['materials']
for i,node in enumerate(added['nodes']):
    node['mesh'] += offset['meshes']
    arm['children'].append(len(b.g['nodes'])+i)
b.b.extend((data/'mesh.bin').read_bytes())
for k,values in added.items():
    b.g[k].extend(values)
look = json.loads((build/(args.base+'_look.json')).read_text())
for k,values in json.loads((data/'look_delta.json').read_text()).items():
    look.setdefault(k,{}).update(values)
shutil.copytree(args.project,dest,ignore=shutil.ignore_patterns('.godot'))
subprocess.run(['patch','--batch','--forward','-p1','-i',str(data/'eye.patch')],cwd=dest,check=True)
for source in (data/'shaders').iterdir():
    shutil.copy2(source,dest/'shaders'/source.name)
b.save(model_path)
(build/(args.tag+'_look.json')).write_text(json.dumps(look,indent=1)+'\n')
for suffix in ('_base.npz','_fit.npz','_shots.json','_expr_shots.json'):
    (build/(args.tag+suffix)).symlink_to(args.base+suffix)
print(model_path, dest, sep='\n')
