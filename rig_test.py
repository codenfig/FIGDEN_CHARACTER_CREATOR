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
assert len(rig.data.bones)==53
act('Enter pose')
assert bpy.context.mode=='POSE'
def points(name):
    ob = parts[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [v.co.copy() for v in ob.data.vertices]

for link,name in figden.controls.chains():
    bone = rig.pose.bones[link]
    target = rig.pose.bones[name]
    assert not target.bone.use_deform
    assert len(bone.constraints)==1
    before = bone.tail.copy()
    garment = 'Trousers' if 'foot' in name else 'Shirt'
    initial = {n:points(n) for n in ('Skin',garment)}
    bone.constraints['FIGDEN IK'].influence = 1
    target.location = Vector((0,.08,.09))
    bpy.context.view_layer.update()
    assert (bone.tail-before).length>.06
    assert (bone.tail-target.head).length<.005
    for n,coords in initial.items():
        assert max((u-v).length for u,v in zip(coords,points(n)))>.002,(name,n)
    act('Reset body')
    bpy.context.view_layer.update()
    assert (bone.tail-before).length<.0001

for side in ('.L','.R'):
    old = points('Shoes')
    toe = rig.pose.bones['toe'+side]
    toe.rotation_mode = 'XYZ'
    toe.rotation_euler.x = .35
    bpy.context.view_layer.update()
    assert max((a-b).length for a,b in zip(old,points('Shoes')))>.01

p.gesture='Grip'
act('KeyHands')
p.face_pose='Smile'
act('Key face')
act('Key body')
assert rig.animation_data.action
act('Exit pose')
assert bpy.context.mode=='OBJECT'
print('RIG PASS')
