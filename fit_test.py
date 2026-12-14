import bpy, os, sys
sys.path.insert(0,os.getcwd())
import figden
figden.register()
p = bpy.context.scene.figden

def act(action):
    assert bpy.ops.figden.action(action=action)=={'FINISHED'}

act('Reset')
p.items['Shirt'].size = .95
act('Create')
rig = bpy.context.object
act('Check fit')
print(p.fit_report)
assert 'Shirt' in p.fit_report
def shirt_pairs():
    return sum(int(line.split()[-1]) for line in p.fit_report.splitlines() if 'Shirt' in line)

before = shirt_pairs()
counts = len(bpy.data.objects),len(bpy.data.meshes)
act('Suggest gap')
print(p.fit_report,p.items['Shirt'].clearance)
assert counts==(len(bpy.data.objects),len(bpy.data.meshes))
assert p.items['Shirt'].clearance>0
act('Update')
act('Check fit')
print(p.fit_report)
assert shirt_pairs()<before
# Exercise the limit explicitly regardless of the first trial's best offset.
p.items['Shirt'].clearance=.035
act('Update')
act('Suggest gap')
assert 'No better gap' in p.fit_report or 'No adjustment' in p.fit_report
p.stance='Wave'
act('Pose')
bpy.context.scene.frame_set(7)
act('Check fit')
assert 'frame 7' in p.fit_report
figden.unregister()
print('FIT PASS')
