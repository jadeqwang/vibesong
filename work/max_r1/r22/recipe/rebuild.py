"""Create an isolated Max blink candidate from a tag with the r21 eye runtime."""
import argparse,json,re,shutil,subprocess
from pathlib import Path
recipe=Path(__file__).resolve().parent
work=recipe.parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('base')
parser.add_argument('tag')
parser.add_argument('--project',type=Path,default=work/'godot')
args=parser.parse_args()
if not re.fullmatch('[a-zA-Z0-9_]+',args.base) or not re.fullmatch('r22[a-zA-Z0-9]+',args.tag):
    parser.error('use a Max base and a fresh r22 tag')
build=work/'build'
target=recipe.parent/args.tag/'godot'
if target.exists() or list(build.glob(args.tag+'.*')) or list(build.glob(args.tag+'_*')):
    parser.error('output tag already exists')
look=json.loads((build/(args.base+'_look.json')).read_text())
for name,values in json.loads((recipe/'look_delta.json').read_text()).items():
    look[name].update(values)
shutil.copytree(args.project,target,ignore=shutil.ignore_patterns('.godot'))
subprocess.run(['patch','--batch','--forward','-p1','-i',str(recipe/'eye.patch')],cwd=target,check=True)
for name in ('aw7_fold.z','aw7_lash.bin'):
    shutil.copy2(recipe/name,target/'shaders'/name)
shutil.copyfile(build/(args.base+'.glb'),build/(args.tag+'.glb'))
(build/(args.tag+'_look.json')).write_text(json.dumps(look,indent=1)+'\n')
for suffix in ('_shots.json','_expr_shots.json','_base.npz','_fit.npz'):
    (build/(args.tag+suffix)).symlink_to(args.base+suffix)
print(args.tag,target)
