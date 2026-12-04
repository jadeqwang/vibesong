# Blender helpers for Jade r12: toon materials, outline, cameras, renders. Imported by build scripts.
import bpy, math, os
from mathutils import Vector

def setup_scene(res=(960,960), bg=(0.78,0.79,0.82)):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_EEVEE_NEXT'
    sc.render.resolution_x,sc.render.resolution_y=res
    sc.render.film_transparent=False
    sc.view_settings.view_transform='Standard'
    sc.eevee.taa_render_samples=16
    w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*bg,1); b.inputs[1].default_value=1.0
    if 'KeySun' not in bpy.data.objects:
        l=bpy.data.lights.new('KeySun','SUN'); l.energy=3.0
        o=bpy.data.objects.new('KeySun',l); sc.collection.objects.link(o)
        o.rotation_euler=(math.radians(55),0,math.radians(-35))
    return sc

def toon_mat(m, shade=(0.80,0.66,0.70), soft=0.02, thresh=0.45, flat=False, tint=(1,1,1), alpha_mode=None):
    """Rebuild material m as a 2-tone toon: texture * (lit ? 1 : shade). Keeps its base-colour image + alpha."""
    nt=m.node_tree; img=None; 
    for n in nt.nodes:
        if n.type=='TEX_IMAGE' and n.image: img=n.image; break
    base_col=(1,1,1,1)
    for n in nt.nodes:
        if n.type=='BSDF_PRINCIPLED' and not img: base_col=tuple(n.inputs['Base Color'].default_value)
    if 'jade_col' in m: base_col=tuple(m['jade_col'])+(1,)
    nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    out=N('ShaderNodeOutputMaterial')
    if img:
        t=N('ShaderNodeTexImage'); t.image=img; col=t.outputs['Color']; alpha=t.outputs['Alpha']
    else:
        r=N('ShaderNodeRGB'); r.outputs[0].default_value=base_col; col=r.outputs[0]; alpha=None
    if tint!=(1,1,1):
        mx=N('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L(col,mx.inputs[1]); mx.inputs[2].default_value=(*tint,1); col=mx.outputs[0]
    if not flat:
        d=N('ShaderNodeBsdfDiffuse'); s2=N('ShaderNodeShaderToRGB'); L(d.outputs[0],s2.inputs[0])
        ramp=N('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=thresh; ramp.color_ramp.elements[1].position=thresh+soft
        L(s2.outputs[0],ramp.inputs[0])
        sh=N('ShaderNodeMixRGB'); sh.blend_type='MULTIPLY'; sh.inputs[0].default_value=1; L(col,sh.inputs[1]); sh.inputs[2].default_value=(*shade,1)
        mix=N('ShaderNodeMixRGB'); L(ramp.outputs[0],mix.inputs[0]); L(sh.outputs[0],mix.inputs[1]); L(col,mix.inputs[2]); col=mix.outputs[0]
    em=N('ShaderNodeEmission'); L(col,em.inputs[0])
    if alpha is not None and (alpha_mode or m.blend_method!='OPAQUE'):
        tr=N('ShaderNodeBsdfTransparent'); ms=N('ShaderNodeMixShader'); L(alpha,ms.inputs[0]); L(tr.outputs[0],ms.inputs[1]); L(em.outputs[0],ms.inputs[2]); L(ms.outputs[0],out.inputs[0])
        m.surface_render_method='BLENDED' if (alpha_mode or m.blend_method)=='BLEND' else 'DITHERED'
    else:
        L(em.outputs[0],out.inputs[0])
    m.use_backface_culling=False

def outline_mat(color=(0.10,0.07,0.08)):
    m=bpy.data.materials.get('JadeOutline')
    if m: return m
    m=bpy.data.materials.new('JadeOutline'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*color,1)
    nt.links.new(e.outputs[0],o.inputs[0]); m.use_backface_culling=True
    return m

def add_outline(ob, thick=0.0012, vgroup=None):
    m=outline_mat()
    if m.name not in [x.name for x in ob.data.materials if x]: ob.data.materials.append(m)
    idx=[x.name if x else '' for x in ob.data.materials].index(m.name)
    md=ob.modifiers.new('Outline','SOLIDIFY'); md.thickness=thick; md.offset=1; md.use_flip_normals=True; md.use_rim=False
    md.material_offset=idx; md.material_offset_rim=idx
    if vgroup: md.vertex_group=vgroup
    return md

def cam(name, target, dist, yaw_deg, pitch_deg=0, lens=85, ortho=None):
    c=bpy.data.cameras.new(name); o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o)
    c.lens=lens; c.clip_start=0.01
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    y=math.radians(yaw_deg); p=math.radians(pitch_deg)
    # character faces -Y in Blender; yaw 0 = front
    d=Vector((math.sin(y)*math.cos(p), -math.cos(y)*math.cos(p), math.sin(p)))
    o.location=Vector(target)+d*dist
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o

def render(path, camera, res=None):
    sc=bpy.context.scene; sc.camera=camera
    if res: sc.render.resolution_x,sc.render.resolution_y=res
    sc.render.filepath=path; sc.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)

def set_keys(ob, **kw):
    for k in ob.data.shape_keys.key_blocks: k.value=0
    for k,v in kw.items(): ob.data.shape_keys.key_blocks[k].value=v
