# xcc copy of Max agent's xmc_glbappend2 (+ 'prims': several primitives (F, material_index) sharing one vertex set, 'UVS': extra TEXCOORD_n); + gm["material_index"] reuses an existing material (MaxBody shares the Body skin material)
"""Append skinned garment meshes to a pinned glb WITHOUT touching its existing bytes' meaning (xcc).
The original JSON entries and binary chunk are kept as-is; new accessors/bufferViews/images/materials/meshes/nodes are appended,
binary data appended after the original chunk. Garment nodes reuse skin 0 and are added to the scene root next to Body.
garment spec: dict(name, V(n,3) Godot rest coords, N(n,3), F(m,3), UV(n,2)|None, J(n,4) joint idx, W(n,4), material dict)"""
import json, struct, numpy as np


def _pad(b, al=4, fill=b'\x00'):
    return b + fill*((-len(b)) % al)


def read(path):
    f = open(path, 'rb'); hdr = f.read(12)
    l, _ = struct.unpack('<II', f.read(8)); j = json.loads(f.read(l))
    l2, _ = struct.unpack('<II', f.read(8)); b = f.read(l2)
    return j, bytearray(b)


def append(src, dst, garments, images=()):
    """images: list of (name, png_bytes); material dicts may reference image index via 'tex': k (position in images)."""
    j, b = read(src)
    for k in ('accessors', 'bufferViews', 'images', 'textures', 'materials', 'meshes', 'nodes', 'samplers'):
        j.setdefault(k, [])

    def add_view(arr, target=None):
        nonlocal b
        b = bytearray(_pad(bytes(b)))
        off = len(b); data = arr.tobytes(); b += data
        bv = dict(buffer=0, byteOffset=off, byteLength=len(data))
        if target: bv['target'] = target
        j['bufferViews'].append(bv); return len(j['bufferViews'])-1

    def add_acc(arr, ctype, typ, target=None, minmax=False, normalized=False):
        v = add_view(arr, target)
        a = dict(bufferView=v, componentType=ctype, count=int(arr.shape[0]), type=typ)
        if normalized: a['normalized'] = True
        if minmax: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
        j['accessors'].append(a); return len(j['accessors'])-1
    img0 = len(j['images']); tex0 = len(j['textures'])
    if images:
        if not j['samplers']: j['samplers'].append(dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497))
        for name, png in images:
            v = add_view(np.frombuffer(png, np.uint8))
            j['images'].append(dict(bufferView=v, mimeType='image/png', name=name))
            j['textures'].append(dict(source=len(j['images'])-1, sampler=0))
    scene_nodes = j['scenes'][j.get('scene', 0)]['nodes']
    body_node = next(i for i, n in enumerate(j['nodes']) if n.get('name') == 'Body')
    parent = next((i for i, n in enumerate(j['nodes']) if body_node in n.get('children', [])), None)
    for gm in garments:
        name = gm['name']
        if 'material_index' in gm or 'prims' in gm:
            mi = gm.get('material_index', -1); m = None
        else:
            m = dict(gm['material'])
        if m is not None and 'tex' in m:
            m.setdefault('pbrMetallicRoughness', {})['baseColorTexture'] = dict(index=tex0 + m.pop('tex'))
        if m is not None and 'ntex' in m:
            m['normalTexture'] = dict(index=tex0 + m.pop('ntex'))
        if m is not None:
            m['name'] = m.get('name', name)
            j['materials'].append(m); mi = len(j['materials'])-1
        attrs = dict(POSITION=add_acc(gm['V'].astype(np.float32), 5126, 'VEC3', 34962, minmax=True),
                     NORMAL=add_acc(gm['N'].astype(np.float32), 5126, 'VEC3', 34962),
                     JOINTS_0=add_acc(gm['J'].astype(np.uint16), 5123, 'VEC4', 34962),
                     WEIGHTS_0=add_acc(gm['W'].astype(np.float32), 5126, 'VEC4', 34962))
        if gm.get('UV') is not None:
            attrs['TEXCOORD_0'] = add_acc(gm['UV'].astype(np.float32), 5126, 'VEC2', 34962)
        for k, arr in gm.get('UVS', {}).items():
            attrs[k] = add_acc(arr.astype(np.float32), 5126, 'VEC2', 34962)
        prims = []
        for (Fp, mip) in (gm['prims'] if 'prims' in gm else [(gm['F'], mi)]):
            ind = add_acc(Fp.astype(np.uint32).reshape(-1, 1), 5125, 'SCALAR', 34963)
            prims.append(dict(attributes=attrs, indices=ind, material=int(mip)))
        j['meshes'].append(dict(name=name, primitives=prims))
        j['nodes'].append(dict(name=name, mesh=len(j['meshes'])-1, skin=0))
        ni = len(j['nodes'])-1
        if parent is not None: j['nodes'][parent].setdefault('children', []).append(ni)
        else: scene_nodes.append(ni)
    b = bytearray(_pad(bytes(b)))
    j['buffers'][0]['byteLength'] = len(b)
    js = _pad(json.dumps(j, separators=(',', ':')).encode(), 4, b' ')
    with open(dst, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(b)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(b), 0x004E4942)); f.write(bytes(b))
