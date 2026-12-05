# blender -b ../build/h9.blend -P mkspring.py : hair3/spring_bones.json (rig's Spring_Hair* chains as they are + sim parameters + colliders)
import bpy, json
a=bpy.data.objects['Armature']; B={}
for b in a.data.bones:
    if b.name.startswith('Spring_Hair'):
        B[b.name]=dict(head=[round(x,4) for x in a.matrix_world@b.head_local],tail=[round(x,4) for x in a.matrix_world@b.tail_local],parent=b.parent.name)
chains={}
for c,(st,dr,gr,rad) in dict(SideR=(0.6,0.5,1.0,0.03),SideL=(0.6,0.5,1.0,0.03),BackR=(0.7,0.55,1.0,0.035),BackC=(0.7,0.55,1.0,0.035),BackL=(0.7,0.55,1.0,0.035),FrontL=(0.9,0.6,1.0,0.018),FrontR=(0.9,0.6,1.0,0.018)).items():
    chains['Hair'+c]=dict(bones=[f'Spring_Hair{c}{i}' for i in (1,2,3,4)],root_parent='Head',stiffness=st,drag=dr,gravity=gr,gravity_dir=[0,0,-1],hit_radius=rad,
        stiffness_curve=[1.0,0.7,0.45,0.3],rotation_limit_deg=[25,35,45,55])
col=[dict(name='head',bone='Head',type='sphere',center=[0,0.0,1.505],radius=0.098),
     dict(name='neck',bone='Neck',type='capsule',a=[0,0.02,1.33],b=[0,0.01,1.42],radius=0.048),
     dict(name='chest',bone='Spine2',type='capsule',a=[-0.07,0.0,1.22],b=[0.07,0.0,1.22],radius=0.115),
     dict(name='shoulderL',bone='LeftShoulder',type='capsule',a=[0.06,0.015,1.325],b=[0.17,0.015,1.30],radius=0.062),
     dict(name='shoulderR',bone='RightShoulder',type='capsule',a=[-0.06,0.015,1.325],b=[-0.17,0.015,1.30],radius=0.062),
     dict(name='upperarmL',bone='LeftArm',type='capsule',a=[0.19,0.015,1.27],b=[0.25,0.01,1.05],radius=0.058),
     dict(name='upperarmR',bone='RightArm',type='capsule',a=[-0.19,0.015,1.27],b=[-0.25,0.01,1.05],radius=0.058),
     dict(name='back',bone='Spine1',type='capsule',a=[0,0.01,1.02],b=[0,0.01,1.18],radius=0.125)]
json.dump(dict(frame='Blender world, metres, Z up, character faces -Y, L = +X',
  note='hair3: the 7 Spring_Hair chains already in the r13d/r15 rig are reused unchanged (4 bones each, parent Head). JadeHair is weighted Head above z 1.40, then chain bone i over z 1.40-1.30-1.20-1.10-0.99 (4 cm blends); back/side chains blended across x (sigma 3.8 cm); verts in front of y=0 below z 1.40 (locks over the chest) go to FrontL/R. Colliders are given for the arms-down pose in world rest coordinates; attach each to its bone. hit_radius is large because each chain carries a sheet of hair, not one strand.',
  bones=B,chains=chains,colliders=col),open('/home/jade/Documents/vibesong/work/jade_r15/hair3/spring_bones.json','w'),indent=1)
print('SPRING',len(B))
