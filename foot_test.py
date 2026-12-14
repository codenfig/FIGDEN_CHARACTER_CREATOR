"""Verify native foot pivots, deformation, rollback and keyed playback."""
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
def points(name):
    ob = parts[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [v.co.copy() for v in ob.data.vertices]

bones = rig.pose.bones
scene = bpy.context.scene
for p.foot_side,side in [('Left','.L'),('Right','.R')]:
    foot = bones['foot'+side]
    toe = bones['toe'+side]
    other = bones['foot'+('.L' if side=='.R' else '.R')]
    for move in figden.foot.MOVES:
        act('Reset body')
        bpy.context.view_layer.update()
        p.foot_move = move
        before = {k:points(k) for k in ('Skin','Shoes')}
        fixed = toe.tail.copy()
        opposite = other.tail.copy()
        old = foot.head.copy()
        act('Foot step')
        print(side,move,(foot.head-old).length)
        assert (other.tail-opposite).length<1e-5
        if move in ('Heel lift','Toe pivot'):
            assert (toe.tail-fixed).length<.0005
        if move=='Heel lift':
            assert foot.head.z>old.z+.01
        for key,vertices in before.items():
            assert max((a-b).length for a,b in zip(vertices,points(key)))>.003

act('Reset body')
bpy.context.view_layer.update()
saved = {b.name:b.matrix.copy() for b in bones}
p.foot_move='Heel lift'
p.foot_angle=-.4
try:
    figden.foot.pose(bpy.context,rig,p)
except ValueError as exc:
    assert 'out of reach' in str(exc)
else:
    raise AssertionError('Expected unreachable ankle')
assert bones['shin.R'].constraints['FIGDEN IK'].influence==0
for b in bones:
    for row,original in zip(b.matrix,saved[b.name]):
        assert (row-original).length<1e-5,b.name
p.property_unset('foot_angle')
scene.frame_set(1)
act('Key body')
scene.frame_set(12)
p.foot_move='Heel lift'
act('Foot step')
act('Key body')
final = points('Shoes')
scene.frame_set(1)
assert max((a-b).length for a,b in zip(final,points('Shoes')))>.01
scene.frame_set(12)
assert max((a-b).length for a,b in zip(final,points('Shoes')))<.0001
print('FOOT PASS')
