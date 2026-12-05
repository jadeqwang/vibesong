# blender -b ../build/h9.blend -P dump.py : posed (arms down like the shots) Body / jacket / top -> out/base.npz (Blender coords)
import bpy, numpy as np, math
H3='/home/jade/Documents/vibesong/work/jade_r15/hair3'
a=bpy.data.objects['Armature']
for n,z in (('LeftArm',-68),('RightArm',68)):
    pb=a.pose.bones[n]; pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0)
D={}
def grab(name,key):
    o=bpy.data.objects[name]; dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles()
    V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',V); D[key+'V']=V.reshape(-1,3)
    N=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('normal',N); D[key+'N']=N.reshape(-1,3)
    t=np.zeros(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); D[key+'T']=t.reshape(-1,3)
    e.to_mesh_clear(); return o
b=grab('Body','b')
for gn in ['ears','head','Head']:
    g=b.vertex_groups.get(gn)
    if g:
        w=np.zeros(len(b.data.vertices),np.float32)
        for v in b.data.vertices:
            for ge in v.groups:
                if ge.group==g.index: w[v.index]=ge.weight
        D['bG_'+gn]=w
print('GROUPS',[g.name for g in b.vertex_groups][:80])
# arms down: rotate about the bone's local axis the way the viewer does (euler deg on the pose), try both and report shoulder height
import mathutils
for n,z in (('LeftArm',-68),('RightArm',68)):
    pb=a.pose.bones[n]; bone=pb.bone; M=bone.matrix_local.copy(); h=M.to_translation()
    R=mathutils.Matrix.Translation(h)@mathutils.Matrix.Rotation(math.radians(-z),4,'Y')@mathutils.Matrix.Translation(-h)
    pb.matrix=R@M
bpy.context.view_layer.update()
print('HAND', a.pose.bones['LeftHand'].head, a.pose.bones['RightHand'].head)
grab('Body','p'); grab('JadeJacket','j'); grab('JadeTop','t')
np.savez(H3+'/out/base.npz',**D); print('DUMPED',{k:v.shape for k,v in D.items()})
