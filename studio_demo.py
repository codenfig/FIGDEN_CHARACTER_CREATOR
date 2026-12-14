import bpy, os, sys
from mathutils import Vector
sys.path.insert(0,os.getcwd())
import figden
figden.register()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
assert bpy.ops.figden.action(action='Create')=={'FINISHED'}
rig=bpy.context.object
p=bpy.context.scene.figden
p.skin_size='2048'
p.variation=.52
p.spacing=-.4
p.eyes=-.35
p.brow=-.34
p.iris_size=.92
p.pupil_size=1.2
p.cheekbones=.36
p.chin=.15
p.bridge=.12
p.iris=(.055,.115,.085)
p.items['Crop'].volume=.73
p.items['Crop'].texture=.85
assert bpy.ops.figden.action(action='Make skin')=={'FINISHED'}
assert bpy.ops.figden.action(action='Update')=={'FINISHED'}
p.face_pose='Custom'
p.grin=.47
p.lift_brows=.12
assert bpy.ops.figden.action(action='Face pose')=={'FINISHED'}
rig.name='FIGDEN Studio'
rig.data.display_type='STICK'
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=96
sc.cycles.use_denoising=False
sc.render.resolution_x=sc.render.resolution_y=800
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
sc.render.filepath='//FIGDEN_Study.png'
figden.select(bpy.context,rig)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.shading.color_type='MATERIAL'
        space.overlay.show_overlays=False
        space.region_3d.view_perspective='CAMERA'
path=os.path.abspath('FIGDEN_Realism_Study.blend')
bpy.ops.wm.save_as_mainfile(filepath=path,compress=True)
bpy.ops.wm.open_mainfile(filepath=path)
rig=bpy.data.objects['FIGDEN Studio']
skin=next(o for o in rig.children if o.get('figden_part')=='Skin')
assert len(skin.data.polygons)>150000 and skin.modifiers[0].object==rig
assert len(rig.data.bones)==57
bpy.ops.render.render(write_still=True)
