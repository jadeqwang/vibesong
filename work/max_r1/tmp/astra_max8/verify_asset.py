"""Compare complete scene definitions and unchanged buffer payloads across each merge."""
import hashlib,json
from pathlib import Path
from textures import Textures
from combine import names
from combine import apply
H=lambda b:hashlib.sha256(b).hexdigest()
def audit(src,dst):
    a,b=Textures(src),Textures(dst)
    for key in a.j.keys()|b.j.keys():
        if key not in ('images','bufferViews','buffers'):assert a.j[key]==b.j[key],key
    assert b.data[:len(a.data)]==a.data
    assert b.j['bufferViews'][:len(a.j['bufferViews'])]==a.j['bufferViews']
    assert a.images.keys()==b.images.keys()
    changed={}
    for n,img in a.images.items():
        new=b.images[n]
        if img==new:continue
        assert n in names,n
        assert {k:v for k,v in img.items() if k!='bufferView'}=={k:v for k,v in new.items() if k!='bufferView'}
        oldhash,newhash=H(a.encoded(n)),H(b.encoded(n))
        if oldhash!=newhash:changed[n]=newhash
    return dict(input=src,output=dst,input_sha256=H(Path(src).read_bytes()),output_sha256=H(Path(dst).read_bytes()),changed_images=changed,original_binary_bytes_preserved=len(a.data),intact_mesh_count=len(a.j['meshes']),animations=[a.get('name') for a in a.j.get('animations',[])])
if __name__=='__main__':
    import sys
    tag=sys.argv[1] if len(sys.argv)>1 else 'am80'
    master='build/'+tag+'.glb'
    out={}
    for title,parent,stem,suffix in [('standing','astra_max5','om42a',''),('guitar','astra_max5','am60','g'),('shirt_standing','astra_max7','am70',''),('shirt_guitar','astra_max7','am70g','g')]:
        src=f'../{parent}/build/{stem}.glb'
        dst=f'build/{tag}{suffix}.glb'
        if parent=='astra_max7':
            dst=f'tmp/combined_{stem}.glb'
            apply(src,dst,master)
        out[title]=audit(src,dst)
    assert all(d['changed_images']==out['standing']['changed_images'] for d in out.values())
    Path('audit/asset.json').write_text(json.dumps(out,indent=1))
