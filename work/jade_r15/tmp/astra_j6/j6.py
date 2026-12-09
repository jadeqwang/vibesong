"""Apply independent Jade body tags to an oj_core_j1c-derived GLB, keeping other edits."""
import argparse
from pathlib import Path
import os
import tempfile

import numpy as np

from panels import OPUS
from splice import Splice, decode, png_bytes
from sleeve import IMAGE, sleeve
from chest import clean_chest
from shape import feet
from jbglb import xs

SOURCE = OPUS / 'build/oj_core_j1c.glb'
TAGS = {'aj60': sleeve, 'aj61': clean_chest, 'aj62': feet}


def merge(before, after, actual, label):
    """Match rows at the edit site, accepting a delta already present on this build."""
    if before.shape != actual.shape or after.shape != before.shape:
        raise ValueError(f'Incompatible shape for {label}')
    take = np.any(before != after, axis=-1)
    old, new, current = before[take], after[take], actual[take]
    is_old = np.all(current == old, axis=-1)
    is_new = np.all(current == new, axis=-1)
    if not np.all(is_old | is_new):
        raise ValueError(f'Conflicting change in {label} at {np.sum(~(is_old | is_new))} edited rows')
    if np.all(is_new):
        return False
    actual[take] = new
    return True


def stack(source, tags):
    ref = Splice(str(SOURCE))
    intended = Splice(str(SOURCE))
    tags = tuple(dict.fromkeys(tags))
    for tag in tags:
        TAGS[tag](intended)
    result = Splice(str(source))
    meshes = []
    if 'aj60' in tags:
        meshes.append('JadeJacket2')
    if 'aj62' in tags:
        meshes += ['JadeBody','JadePants2','JadeShoes2','JadeShoeSole','JadeCargoWebbing']
    for mesh in meshes:
        for attr in ('indices','TEXCOORD_0','JOINTS_0','WEIGHTS_0'):
            if not np.array_equal(ref.attr(mesh,attr),result.attr(mesh,attr)):
                raise ValueError(f'Incompatible {mesh} {attr}')
        for attr in ('POSITION','NORMAL'):
            actual = result.attr(mesh,attr)
            if merge(ref.attr(mesh,attr),intended.attr(mesh,attr),actual,f'{mesh}/{attr}'):
                result.put_attr(mesh,attr,actual)
    if 'aj60' in tags or 'aj61' in tags:
        before, after, actual = [decode(model.image_bytes(IMAGE)) for model in (ref,intended,result)]
        if merge(before,after,actual,IMAGE):
            result.replace_image(IMAGE,png_bytes(actual))
    if 'aj62' in tags:
        def joints(model):
            skin = model.J['skins'][0]
            return [model.J['nodes'][i]['name'] for i in skin['joints']]
        if joints(ref) != joints(result):
            raise ValueError('Incompatible foot bind order')
        binds = [model.J['skins'][0]['inverseBindMatrices'] for model in (ref,intended,result)]
        before, after, actual = [model.get(i) for model,i in zip((ref,intended,result),binds)]
        if merge(before,after,actual,'foot inverse binds'):
            result.put(binds[2],actual)
        for name in ['LeftFoot','RightFoot']:
            a,b,c = [next(n for n in model.J['nodes'] if n.get('name')==name) for model in (ref,intended,result)]
            if c['translation'] not in (a['translation'],b['translation']):
                raise ValueError(f'Conflicting {name} rest translation')
            c['translation'] = b['translation']
        glob = xs.node_globals(result.J)
        skin = result.J['skins'][0]
        binds_now = result.get(skin['inverseBindMatrices']).reshape(-1,4,4)
        for k, joint in enumerate(skin['joints']):
            if result.J['nodes'][joint]['name'] in ('LeftFoot','RightFoot','LeftToeBase','RightToeBase'):
                if not np.allclose(glob[joint] @ binds_now[k].T, np.eye(4), atol=1.e-4):
                    raise ValueError('Foot bind matrices do not match the target rig')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('tags', choices=TAGS.keys(), nargs='+')
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error('Supply a distinct output path to preserve the source.')
    result = stack(args.source,args.tags)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=args.output.parent, suffix='.glb')
    os.close(fd)
    try:
        result.save(temporary)
        os.replace(temporary,args.output)
    finally:
        Path(temporary).unlink(missing_ok=True)

if __name__ == '__main__':
    main()
