"""Copy exactly one already-gated ringlet atlas into a dressed build."""
import sys
from male.xcc_glb import GLB

def locate(b):
    mat=next(m for m in b.J['materials'] if m['name']=='Charlie_Ringlets')
    t=mat['pbrMetallicRoughness']['baseColorTexture']['index']
    return b.J['images'][b.J['textures'][t]['source']]

def apply(source, hair_source, output):
    hair=GLB(hair_source)
    img=locate(hair)
    view=hair.J['bufferViews'][img['bufferView']]
    offset=view.get('byteOffset',0)
    png=bytes(hair.bin[offset:offset+view['byteLength']])
    del hair
    b=GLB(source)
    dest=locate(b)
    b.bin.extend(bytes(-len(b.bin)%4))
    offset=len(b.bin)
    b.bin.extend(png)
    b.J['bufferViews'].append(dict(buffer=0,byteOffset=offset,byteLength=len(png)))
    dest['bufferView']=len(b.J['bufferViews'])-1
    b.J['buffers'][0]['byteLength']=len(b.bin)
    b.save(output)

if __name__=='__main__':apply(*sys.argv[1:4])
