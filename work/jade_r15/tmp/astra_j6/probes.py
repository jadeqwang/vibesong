from panels import *
from splice import *
import json
s=Splice('build/base.glb')
for k in ['JadeTop2','JadeJacket2']:
    im=decode(s.image_bytes(k+'_tex'))
    cv2.imwrite('tmp/'+k+'.jpg',cv2.resize(im,(512,512)))
tex=decode(s.image_bytes('JadeJacket2_tex'))
tex[:1018]=[190,193,198]
s.replace_image('JadeJacket2_tex',png_bytes(tex))
s.save('build/flat.glb')
s=Splice('build/base.glb')
for node in s.J['nodes']:
    if node.get('name')=='JadeHeadphones':
        node.pop('mesh');node.pop('skin',None)
s.save('build/nohp.glb')
s=Splice('build/base.glb')
norm=s.attr('JadeJacket2','NORMAL');sel=s.attr('JadeJacket2','TEXCOORD_0')[:,1]<.498
norm[sel]=[0,0,1]
s.put_attr('JadeJacket2','NORMAL',norm);s.save('build/even.glb')
json.dump(json.load(open(OPUS/'audit/body4.json'))[:1],open('audit/front.json','w'))
