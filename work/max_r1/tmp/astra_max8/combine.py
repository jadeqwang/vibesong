"""Transfer the finished eye textures to another compatible standing or guitar GLB."""
import argparse
from hashlib import sha256
from pathlib import Path

from textures import Textures

ROOT = Path(__file__).resolve().parent
names = ('r6profile_l1', 'aw4Highl', 'aw4Highr', 'r8c21_lash')


def apply(src, dst, master=ROOT / 'build/am80.glb'):
    if Path(src).resolve() == Path(dst).resolve():
        raise ValueError('Choose a separate output GLB')
    original = Textures(ROOT / '../astra_max5/build/om42a.glb')
    donor = Textures(master)
    target = Textures(src)
    applied = []

    for name in names:
        if name not in target.images:
            raise ValueError(f'Missing eye texture {name}')
        old = sha256(original.encoded(name)).digest()
        new = sha256(donor.encoded(name)).digest()
        current = sha256(target.encoded(name)).digest()
        if current == new:
            continue
        if current != old:
            raise ValueError(f'Independent eye edit in {name}')
        target.replace(name, donor.image(name))
        applied.append(name)

    target.save(dst)
    return applied


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(', '.join(apply(args.source, args.output)))
