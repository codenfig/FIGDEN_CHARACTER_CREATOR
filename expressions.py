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
sc.cycles.samples=28
sc.cycles.use_denoising=False
sc.render.resolution_x=820
sc.render.resolution_y=320
sc.render.resolution_percentage=100
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.22,.29,.38,1)
for i,style in enumerate(['Smile','Custom','OH']):
    sc.cursor.location.x=(i-1)*.45
    bpy.ops.figden.action(action='Create')
    sc.figden.face_pose=style
    sc.figden.blink_left=1
    sc.figden.grin=.85
    sc.figden.look_x=-.7
    bpy.ops.figden.action(action='Face pose')
    bpy.context.object.rotation_euler.z=.16
focus=Vector((0,0,1.60))
for loc,energy in [((-2,-2,3),230),((2,-1,1.7),100),((0,1,3),200)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    light=bpy.context.object
    light.data.energy=energy
    light.data.size=2
    light.rotation_euler=(focus-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-6,1.60))
sc.camera=bpy.context.object
sc.camera.rotation_euler=(focus-sc.camera.location).to_track_quat('-Z','Y').to_euler()
sc.camera.data.type='ORTHO'
sc.camera.data.ortho_scale=1.35
sc.render.filepath=os.path.abspath('expressions.png')
bpy.ops.render.render(write_still=True)
figden.unregister()
