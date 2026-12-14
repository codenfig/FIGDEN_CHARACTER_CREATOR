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
act('Animate')
control = bpy.context.object
parts = {o['figden_animation_part']:o for o in control.children if o.get('figden_animation_part')}
assert len(parts)==19
for ob in parts.values():
    assert all(control.data.bones[g.name].use_deform for g in ob.vertex_groups)
    assert all(abs(sum(g.weight for g in v.groups)-1)<.0001 for v in ob.data.vertices)
    assert ob.modifiers[0].object==control
def coords(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [v.co.copy() for v in evaluated.data.vertices]
before = {k:coords(parts[k]) for k in ['Skin','Shirt','Jacket','Custom','Shoes']}
control.pose.bones['hand_ik.R'].location.z += .25
bpy.context.view_layer.update()
for k, points in before.items():
    delta=max((v-w).length for v,w in zip(points,coords(parts[k])))
    print(k,delta)
    assert delta<.001 if k=='Shoes' else delta>.005
assert len(rig.children)==19
with tempfile.TemporaryDirectory() as d:
    import struct,json
    p.format="GLB"
    act("Export",d+"/rigged.glb")
    with open(d+"/rigged.glb","rb") as stream:
        stream.seek(12)
        size,kind=struct.unpack("<I4s",stream.read(8))
        data=json.loads(stream.read(size))
        assert len(data["meshes"])==19 and data["skins"]
        assert sum("skin" in n for n in data["nodes"])==19
figden.select(bpy.context,rig)
act("Update")
assert all(ob.modifiers[0].object==control for ob in parts.values())
figden.unregister()
print('PASS')
