import bpy, sys, os, tempfile
sys.path.insert(0,os.getcwd())
import figden
figden.register()
p = bpy.context.scene.figden
def act(a,path=''):
    assert bpy.ops.figden.action(action=a,filepath=path)=={'FINISHED'}
act('Create')
rig = bpy.context.object
p.source=bpy.data.objects["FIGDEN Shirt"]
act("Bind")
for item in p.items:
    item.worn = True
p.form='Male'
p.height=2
p.expression='Smile'
act('Update')
assert len(rig.children)==19
for ob in rig.children:
    assert not ob.data.validate()
    assert all(v.groups for v in ob.data.vertices)
    assert ob.modifiers[0].object==rig
with tempfile.TemporaryDirectory() as d:
    file=d+'/test.json'
    act('Save',file)
    act('Reset')
    act('Load',file)
    assert p.height==2
    p.selected="Shirt"
    act('Save asset',file)
    p.items['Shirt'].worn=False
    act('Import asset',file)
    assert p.items['Shirt'].worn
    p.stance='Wave'
    def sleeve():
        shirt=next(o for o in rig.children if o["figden_part"]=="Shirt")
        return [v.co.copy() for v in shirt.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]
    rest=sleeve()
    act('Pose')
    assert max((v-w).length for v,w in zip(rest,sleeve()))>.05
    for p.format in ('OBJ','FBX','GLB','glTF'):
        act('Export',d+'/test')
        assert os.path.getsize(d+'/test.'+p.format.lower())>100
bpy.ops.preferences.addon_enable(module='rigify')
act('Rigify')
assert bpy.context.object!=rig
assert bpy.ops.pose.rigify_generate()=={"FINISHED"}
figden.unregister()
print('PASS')
