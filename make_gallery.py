"""Rebuild the bundled presets and sidecar images from a fresh Blender session."""
import bpy
import sys
import os
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,os.getcwd())
import figden

root = Path('figden/starter').resolve()
root.mkdir(exist_ok=True)
figden.register()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=False
scene.render.resolution_x=scene.render.resolution_y=192
scene.render.resolution_percentage=100
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.15,.21,.29,1)
focus=Vector((0,0,1.25))
for xyz,power in [((-1,-1,2.4),90),((1,-1,1.6),38),((.3,.7,2),58)]:
    bpy.ops.object.light_add(type='AREA',location=xyz)
    light=bpy.context.object
    light.data.energy=power
    light.data.size=1.2
    light.rotation_euler=(focus-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-4,1.35))
scene.camera=bpy.context.object
scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=1.39
p=scene.figden
for i,(name,form,style,hair,skin) in enumerate([
        ('Amani','Female','Campus','Twin Puffs',(.18,.059,.028)),
        ('Juma','Male','Weekend','Afro',(.11,.036,.016)),
        ('Neema','Female','Evening','Locs',(.31,.114,.053)),
        ('Baraka','Male','Trail','Crop',(.22,.083,.039))]):
    bpy.ops.figden.action(action='Reset')
    p.form,p.outfit,p.skin=form,style,skin
    p.jaw=.38 if form=='Male' else -.28
    p.expression='Smile' if i!=1 else 'Neutral'
    p.items['Earrings'].worn=i in (0,2)
    p.items['Glasses'].worn=i==3
    p.items['Jacket'].color=(.028,.12,.095)
    bpy.ops.figden.action(action='Outfit')
    bpy.ops.figden.action(action='Hair',style=hair)
    bpy.ops.figden.action(action='Update' if i else 'Create')
    bpy.context.object.rotation_euler.z=.18 if i%2 else -.18
    bpy.ops.figden.action(action='Save',filepath=str(root/(name+'.json')))
    scene.render.filepath=str(root/(name+'.png'))
    bpy.ops.render.render(write_still=True)
figden.unregister()
