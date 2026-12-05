"""Assign plain review swatches to the existing body below the neck."""
import bpy
import math

body = bpy.data.objects['Body']
mesh = body.data
def swatch(name, color):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1.0)
    shader.inputs['Roughness'].default_value = 0.88
    mesh.materials.append(material)
    return len(mesh.materials) - 1

tee = swatch('Charlie_Charcoal_Proxy', (.028,.026,.026))
denim = swatch('Charlie_Denim_Proxy', (.035,.043,.055))
for polygon in mesh.polygons:
    x,y,z=polygon.center
    if z < .80 and abs(x) < .33:
        polygon.material_index=denim
    elif abs(x)<.285 and z < 1.315 + .022*min(1,abs(x)/.055) + .012*max(-1,min(1,y/.055)):
        polygon.material_index=tee
