"""Read embedded PNGs and append replacement views to a single-buffer GLB."""
import io
import json
import os
from pathlib import Path
import struct
from tempfile import NamedTemporaryFile

from PIL import Image


class Textures:
    def __init__(self, path):
        with Path(path).open('rb') as source:
            magic, version, length = struct.unpack('<4sII', source.read(12))
            if (magic, version) != (b'glTF', 2):
                raise ValueError('Expected a GLB 2 file')
            size, kind = struct.unpack('<I4s', source.read(8))
            if kind != b'JSON':
                raise ValueError('Missing scene JSON')
            self.j = json.loads(source.read(size))
            size, kind = struct.unpack('<I4s', source.read(8))
            if kind != b'BIN\0' or len(self.j['buffers']) != 1:
                raise ValueError('Expected one embedded binary buffer')
            self.data = bytearray(source.read(size))
            if len(self.data) != size or source.tell() != length:
                raise ValueError('Incomplete or unsupported GLB')
        self.images = {image['name']: image for image in self.j['images']}

    def encoded(self, name):
        view = self.j['bufferViews'][self.images[name]['bufferView']]
        start = view.get('byteOffset', 0)
        return self.data[start:start + view['byteLength']]

    def image(self, name):
        with Image.open(io.BytesIO(self.encoded(name))) as image:
            return image.convert('RGBA')

    def replace(self, name, image):
        encoded = io.BytesIO()
        image.save(encoded, 'PNG')
        content = encoded.getvalue()
        self.data.extend(bytes(-len(self.data) % 4))
        self.images[name]['bufferView'] = len(self.j['bufferViews'])
        self.j['bufferViews'].append(dict(buffer=0, byteOffset=len(self.data),
                                          byteLength=len(content)))
        self.data.extend(content)

    def save(self, path):
        self.data.extend(bytes(-len(self.data) % 4))
        self.j['buffers'][0]['byteLength'] = len(self.data)
        scene = json.dumps(self.j, separators=(',', ':')).encode()
        scene += b' ' * (-len(scene) % 4)
        header = struct.pack('<4sIII4s', b'glTF', 2,
                             28 + len(scene) + len(self.data), len(scene), b'JSON')
        with NamedTemporaryFile(dir=Path(path).parent, delete=False) as output:
            temporary = Path(output.name)
            try:
                output.write(header)
                output.write(scene)
                output.write(struct.pack('<I4s', len(self.data), b'BIN\0'))
                output.write(self.data)
                output.flush()
                output.close()
                os.replace(temporary, path)
            finally:
                temporary.unlink(missing_ok=True)
