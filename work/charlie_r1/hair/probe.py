from score import *
names=['head_front','head_q34_l','head_profile_l','head_q34_r','head_profile_r','head_high_front','head_q34_high','head_q34_low']
s=Image.new('RGB',(256*4,200*2))
for i,n in enumerate(names):
 a,sil,cap=reference(n);a[cap]=a[cap]*.5+[0,90,0];s.paste(Image.fromarray(a[:800]).resize((256,200)),(i%4*256,i//4*200))
s.save(W/'caps.jpg')
