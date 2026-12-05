"""Local linear subdivision with explicit key-delta and fitted-normal interpolation across the submental corner."""
import bpy,numpy as np
def rounded(ob):
    me=ob.data;me.calc_loop_triangles()
    key=me.shape_keys.key_blocks;N=len(me.vertices)
    def positions(points):
        a=np.empty((len(points),3),'float32');points.foreach_get('co',a.ravel());return a
    P0=positions(key[0].data)
    # Carry original corner normals through the new loops. Surface shading away from the patch stays fitted.
    normal=me.attributes.new('charlie_saved_normals','FLOAT_VECTOR','CORNER')
    a=np.empty((len(me.loops),3),'float32');me.corner_normals.foreach_get('vector',a.ravel());normal.data.foreach_set('vector',a.ravel())
    for i,k in enumerate(key):
        att=me.attributes.new(f'charlie_delta_{i}','FLOAT_VECTOR','POINT');att.data.foreach_set('vector',(positions(k.data)-P0).ravel())
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;ob.active_shape_key_index=0
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_mode(type='FACE');bpy.ops.mesh.select_all(action='DESELECT');bpy.ops.object.mode_set(mode='OBJECT')
    count=0
    for f in me.polygons:
        x,ny,h=P0[list(f.vertices)].mean(0);z=-ny
        if f.material_index==0 and abs(x)<.054 and 1.343<h<1.394 and .025<z<.111:
            f.select=True;count+=1
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.subdivide(number_cuts=2,smoothness=0,quadcorner='INNERVERT');bpy.ops.object.mode_set(mode='OBJECT')
    base=positions(me.vertices);P=base.copy()
    x,ny,h=P.T;z=-ny
    def ramp(u):u=np.clip(u,0,1);return u*u*(3-2*u)
    # Concentrate relaxation on the chin-to-throat bend. The chin pad, lips and sides of the jaw are pinned.
    w=ramp((.055-abs(x))/.021)*ramp((z-.020)/.014)*ramp((.111-z)/.010)*ramp((h-1.335)/.019)*ramp((1.398-h)/.012)
    ed=np.array([e.vertices[:] for e in me.edges]);a,b=np.vstack((ed,ed[:,::-1])).T
    length=np.maximum(.0007,np.linalg.norm(base[a]-base[b],axis=1));weight=1/length
    den=np.bincount(a,weight,minlength=len(P))
    for it in range(12):
        avg=np.zeros_like(P);np.add.at(avg,a,P[b]*weight[:,None]);avg/=np.maximum(den,1)[:,None]
        diff=(avg-P)*(.52*w[:,None]);diff[:,0]*=.15
        P+=diff;delta=P-base;mag=np.linalg.norm(delta,axis=1);P=base+delta*np.minimum(1,.0027/np.maximum(mag,1e-9))[:,None]
    for i,k in enumerate(key):
        attr=me.attributes[f'charlie_delta_{i}'];delta=np.empty_like(P);attr.data.foreach_get('vector',delta.ravel())
        k.data.foreach_set('co',(P+delta).ravel());me.attributes.remove(attr)
    me.vertices.foreach_set('co',P.ravel());me.update()
    normal=me.attributes['charlie_saved_normals'];cn=np.empty((len(me.loops),3),'float32')
    normal.data.foreach_get('vector',cn.ravel());cn/=np.maximum(np.linalg.norm(cn,axis=1)[:,None],1e-8)
    me.normals_split_custom_set(cn.tolist());me.attributes.remove(normal);me.update()
    print('ROUND_CHIN',count,'polys, new verts',len(me.vertices)-N,'max move mm',round(np.linalg.norm(P-base,axis=1).max()*1000,2))
