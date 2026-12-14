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
assert len(rig.children)==20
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
assert len(parts)==20
for ob in parts.values():
    assert all(control.data.bones[g.name].use_deform for g in ob.vertex_groups)
    assert all(abs(sum(g.weight for g in v.groups)-1)<.0001 for v in ob.data.vertices)
    assert ob.modifiers[0].object==control
def coords(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [v.co.copy() for v in evaluated.data.vertices]
def verify_digits(armature,skin,prefix):
    figden.select(bpy.context,armature)
    assert sum(b.name.startswith(prefix+'finger_') for b in armature.data.bones)==28
    original=coords(skin)
    for side,label in [('.L','Left'),('.R','Right')]:
        p.hand_side=label
        for digit in figden.DIGITS:
            p.gesture='Custom'
            for d in figden.DIGITS:
                setattr(p,'bend_'+d,float(d==digit))
            act('Hands')
            changed={i for i,(a,b) in enumerate(zip(original,coords(skin))) if (a-b).length>1e-5}
            allowed={v.index for v in skin.data.vertices if any(
                skin.vertex_groups[g.group].name.startswith(prefix+'finger_'+digit+'.')
                and skin.vertex_groups[g.group].name.endswith(side) for g in v.groups)}
            assert changed and changed<=allowed,(prefix,digit,side,len(changed-allowed))
            p.gesture='Rest'
            act('Hands')
    p.hand_side='Both'
    for gesture in ('Grip','Point','Victory','Relaxed','Rest'):
        p.gesture=gesture
        act('Hands')
    assert max((a-b).length for a,b in zip(original,coords(skin)))<1e-5


verify_digits(rig,next(o for o in rig.children if o['figden_part']=='Skin'),'')
verify_digits(control,parts['Skin'],'DEF-')
before = {k:coords(parts[k]) for k in ['Skin','Shirt','Jacket','Custom','Shoes']}
control.pose.bones['hand_ik.R'].location.z += .25
bpy.context.view_layer.update()
for k, points in before.items():
    delta=max((v-w).length for v,w in zip(points,coords(parts[k])))
    print(k,delta)
    assert delta<.001 if k=='Shoes' else delta>.005
assert len(rig.children)==20
with tempfile.TemporaryDirectory() as d:
    import struct,json
    p.format="GLB"
    act("Export",d+"/rigged.glb")
    with open(d+"/rigged.glb","rb") as stream:
        stream.seek(12)
        size,kind=struct.unpack("<I4s",stream.read(8))
        data=json.loads(stream.read(size))
        assert len(data["meshes"])==20 and data["skins"]
        assert sum("skin" in n for n in data["nodes"])==20
        names={data["nodes"][i]["name"] for skin in data["skins"] for i in skin["joints"]}
        assert sum(n.startswith("DEF-finger_") for n in names)==28
figden.select(bpy.context,rig)
act("Update")
assert all(ob.modifiers[0].object==control for ob in parts.values())
# Exercise temporary geometry and cancellation with an unrelated character present.
act('Reset')
act('Create')
other = bpy.context.object
other_preset = other['preset']
figden.select(bpy.context,rig)
original = rig['preset']
original_parts = set(rig.children)
counts = lambda: (len(bpy.data.objects),len(bpy.data.meshes),len(bpy.data.materials))
baseline = counts()
selected_part = next(iter(original_parts))
figden.select(bpy.context,selected_part)
session = figden.Preview(rig)
session.draw({'height':1.5,'expression':'Blink'})
assert 'White' not in session.objects
shirt = session.objects['Shirt']
z = max(v.co.z for v in shirt.data.vertices)
session.draw({'height':2.0,'expression':'Smile','jaw':.6})
assert 'White' in session.objects
assert max(v.co.z for v in shirt.data.vertices)>z+.2
session.draw({'height':1.8,'expression':'Blink'})
assert 'White' not in session.objects
session.close()
assert bpy.context.object==selected_part and selected_part.select_get()
assert counts()==baseline and rig['preset']==original
assert set(rig.children)==original_parts and all(not o.hide_get() for o in original_parts)
assert bpy.ops.figden.preview(height=1.6,jaw=.7,expression='Smile')=={'FINISHED'}
assert abs(json.loads(rig['preset'])['height']-1.6)<.001
assert other['preset']==other_preset and len(rig.children)==20
legacy = json.loads(figden.dump(p))
del legacy["iris"],legacy["variation"]
from figden.model import geometry
for key in figden.LIMBS:
    legacy.pop(key,None)
    setattr(p,key,.6)
figden.restore(p,legacy)
assert all(getattr(p,k)==0 for k in figden.LIMBS)
for value in (-1.,0.,1.):
    p.foot_length = p.finger_spread = p.finger_curl = value
    shapes = list(geometry(p,{'Shoes'}))
    labels = [name for name,_,_ in shapes]
    for side in ('.L','.R'):
        for digit in ('Thumb','Index','Middle','Ring','Little','Toe1','Toe2','Toe3','Toe4','Toe5'):
            name = digit+side
            assert labels.count(name)==1
            groups = shapes[labels.index(name)][2][2]
            if digit.startswith('Toe'):
                assert set(groups)=={'foot'+side}
            else:
                assert len(groups)==(2 if digit=='Thumb' else 3)
    shoe_tip = min(v[1] for _,mat,(vs,_,_) in shapes if mat=='Shoes' for v in vs)
    toe_tip = min(v[1] for name,_,(vs,_,_) in shapes if name.startswith('Toe') for v in vs)
    assert shoe_tip < toe_tip-.01
    if value>-1:
        assert shoe_tip < previous_tip
    previous_tip = shoe_tip
p.variation = .8
figden.restore(p,legacy)
assert abs(p.variation-.32)<1e-5
assert len(figden.garment.anchors(p))==1728
p.iris=(.04,.25,.18)
p.variation=.5
act("Update")
iris=next(o for o in rig.children if o["figden_part"]=="Iris")
assert abs(iris.active_material.diffuse_color[1]-.25)<.001
assert json.loads(rig["preset"])["variation"]==.5
# Evaluate two keyed gestures at their frame positions.
figden.select(bpy.context,control)
p.hand_side='Left'
p.gesture='Rest'
bpy.context.scene.frame_set(1)
act('KeyHands')
p.gesture='Grip'
bpy.context.scene.frame_set(12)
act('KeyHands')
joint=control.pose.bones['DEF-finger_index.01.L']
bpy.context.scene.frame_set(1)
assert joint.rotation_quaternion.angle<.001
bpy.context.scene.frame_set(12)
assert joint.rotation_quaternion.angle>.5
assert control.pose.bones['DEF-finger_index.01.R'].rotation_quaternion.angle<.001
figden.unregister()
print('PASS')
