import bpy, os, sys
from mathutils import Vector
sys.path.insert(0,os.getcwd())
import figden
figden.register()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.figden.action(action='Create')
bpy.ops.figden.action(action="Make skin")
bpy.ops.figden.action(action="Update")
bpy.ops.figden.action(action="Skin UV",filepath=os.path.abspath("skin.svg"))
image=bpy.data.images[bpy.context.scene.figden.skin_image]
image.save(filepath=os.path.abspath("skin.png"))
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=64
sc.cycles.use_denoising=False
sc.render.resolution_x=sc.render.resolution_y=540
sc.render.resolution_percentage=100
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.22,.29,.38,1)
focus=Vector((0,0,1.58))
for loc,energy in [((-.5,-.7,2.2),20),((.6,-.35,1.7),6),((.3,.48,2),24)]:
    bpy.ops.object.light_add(type='AREA', location=loc)
    light=bpy.context.object
    light.data.energy=energy
    light.data.size=.65
    light.rotation_euler=(focus-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(.28,-1,1.61))
sc.camera=bpy.context.object
sc.camera.rotation_euler=(focus-sc.camera.location).to_track_quat('-Z','Y').to_euler()
sc.camera.data.type='ORTHO'
sc.camera.data.ortho_scale=.46
sc.render.filepath=os.path.abspath('skincheck.png')
bpy.ops.render.render(write_still=True)
figden.unregister()
