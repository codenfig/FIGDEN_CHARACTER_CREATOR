import bpy, os, sys
from mathutils import Vector
sys.path.insert(0,os.getcwd())
import figden
figden.register()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.figden.action(action='Create')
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
rig=next(o for o in sc.objects if o.get('figden_rig'))
figden.select(bpy.context,rig)
sc.frame_start=1
sc.frame_end=96
sc.render.fps=24
sc.cycles.samples=16
p=sc.figden
for frame,pose in [(1,'Neutral'),(8,'Neutral'),(11,'Blink'),(14,'Neutral'),
                   (25,'Smile'),(36,'Custom'),(41,'Smile'),(49,'Neutral'),
                   (56,'OH'),(63,'EE'),(70,'MBP'),(78,'Surprise'),(88,'Smile'),(96,'Neutral')]:
    sc.frame_set(frame)
    p.face_pose=pose
    p.blink_left=1
    p.grin=1
    p.look_x=-.5
    bpy.ops.figden.action(action='Key face')
    sc.timeline_markers.new('Wink' if pose=='Custom' else pose,frame=frame)
sc.frame_set(1)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
        area.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('FIGDEN_Face_Demo.blend'))
figden.unregister()
