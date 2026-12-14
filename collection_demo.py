"""Run in a fresh background Blender process only."""
import os,sys,bpy
from mathutils import Vector
sys.path.insert(0,os.getcwd())
import figden
figden.register()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=24
sc.cycles.use_denoising=False
sc.render.resolution_x=1300
sc.render.resolution_y=600
sc.render.resolution_percentage=100
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.22,.29,.38,1)
for i,style in enumerate(list(figden.collection.LOOKS)):
    sc.cursor.location.x=(i-2)*.91
    sc.figden.form='Male' if i in (1,2) else 'Female'
    sc.figden.outfit=style
    bpy.ops.figden.action(action='Outfit')
    bpy.ops.figden.action(action='Create')
    bpy.context.object.rotation_euler.z=.16
focus=Vector((0,0,.91))
for loc,energy in [((-2,-2,3),230),((2,-1,1.7),100),((0,1,3),200)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    light=bpy.context.object
    light.data.energy=energy
    light.data.size=2
    light.rotation_euler=(focus-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-6,1.34))
sc.camera=bpy.context.object
sc.camera.rotation_euler=(focus-sc.camera.location).to_track_quat('-Z','Y').to_euler()
sc.camera.data.type='ORTHO'
sc.camera.data.ortho_scale=4.65
sc.render.filepath=os.path.abspath('FIGDEN_Wardrobe.png')
bpy.ops.render.render(write_still=True)
figden.unregister()
