"""Headless test of all four native IK chains and pose-mode operators."""
import bpy, os, sys
from mathutils import Vector
sys.path.insert(0,os.getcwd())
import figden
figden.register()

def act(action):
    assert bpy.ops.figden.action(action=action)=={'FINISHED'}

act('Create')
act('Update')
rig = bpy.context.object
parts = {o['figden_part']:o for o in rig.children}
p = bpy.context.scene.figden
assert len(rig.data.bones)==57
act('Enter pose')
def update():
    bpy.context.view_layer.update()

for link,name in figden.controls.chains():
    lower = rig.pose.bones[link]
    upper = lower.parent
    pole = rig.pose.bones[figden.controls.pole_name(link)]
    assert not pole.bone.use_deform
    lower.rotation_mode = "XYZ"
    lower.rotation_euler.x = .52 if link.startswith("shin") else -.5
    upper.rotation_mode = "XYZ"
    upper.rotation_euler.z = .22
    update()
    for action in ('Match IK','Match FK'):
        if action=='Match FK':
            start = lower.head.copy()
            pole.location.x += .19
            rig.pose.bones[name].location.z += .085
            update()
            assert (lower.head-start).length>.01
        tip = rig.pose.bones[name.removeprefix("target_")]
        orientation = tip.matrix.to_quaternion()
        joint,end = lower.head.copy(),lower.tail.copy()
        assert bpy.ops.figden.action(action=action,style=link)=={'FINISHED'}
        update()
        errors = (lower.head-joint).length,(lower.tail-end).length
        print(link,action,errors)
        assert max(errors)<.0001
        assert abs(orientation.dot(tip.matrix.to_quaternion()))>.99999
    act('Reset body')
    update()
print('SWITCH PASS')
