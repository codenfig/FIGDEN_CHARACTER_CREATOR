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
import math
def assert_uv(obj):
    mesh=obj.data
    layer=mesh.uv_layers.active
    assert layer and len(layer.data)==len(mesh.loops)
    coords=[tuple(c.uv) for c in layer.data]
    assert all(math.isfinite(x) and 0<=x<=1 for pair in coords for x in pair)
    for face in mesh.polygons:
        points=[coords[i] for i in face.loop_indices]
        area=sum(x*b-y*a for (x,y),(a,b) in zip(points,points[1:]+points[:1]))
        assert abs(area)>1e-12,(obj.name,face.index,area)
    return coords
old_uv=assert_uv(p.source)
act("Bind")
for item in p.items:
    item.worn = item.name not in figden.SLOTS[1:]
p.form='Male'
p.height=2
p.expression='Smile'
act('Update')
assert len(rig.children)==29+len(figden.collection.STYLES)
for ob in rig.children:
    assert not ob.data.validate()
    coords_uv=assert_uv(ob)
    if ob["figden_part"]=="Custom":
        assert coords_uv==old_uv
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
assert len(parts)==29+len(figden.collection.STYLES)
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
assert len(rig.children)==29+len(figden.collection.STYLES)
with tempfile.TemporaryDirectory() as d:
    import struct,json
    p.format="GLB"
    act("Export",d+"/rigged.glb")
    with open(d+"/rigged.glb","rb") as stream:
        stream.seek(12)
        size,kind=struct.unpack("<I4s",stream.read(8))
        data=json.loads(stream.read(size))
        assert len(data["meshes"])==29+len(figden.collection.STYLES) and data["skins"]
        assert all("TEXCOORD_0" in prim["attributes"] for mesh in data["meshes"] for prim in mesh["primitives"])
        assert sum("skin" in n for n in data["nodes"])==29+len(figden.collection.STYLES)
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
assert other['preset']==other_preset and len(rig.children)==29+len(figden.collection.STYLES)
legacy = json.loads(figden.dump(p))
del legacy["iris"],legacy["variation"]
from figden.model import geometry
def measure():
    meshes={label:vs for label,material,(vs,fs,groups) in geometry(p,{'Shirt'}) if material in ('Skin','Shirt') and label in ('Core','Shirt')}
    # Use the first shirt component for the torso, excluding sleeves.
    shirt=next(vs for label,mat,(vs,_,_) in geometry(p,{'Shirt'}) if mat=='Shirt')
    return [max(abs(y) for x,y,z in verts if abs(z-level)<1e-6)
            for level in (1.09,1.29) for verts in (meshes['Core'],shirt)]

p.waist=p.chest=-1
small=measure()
p.waist=p.chest=1
large=measure()
assert all(x>y for x,y in zip(large,small))
for sizes in (small,large):
    assert sizes[0]<sizes[1] and sizes[2]<sizes[3]
p.waist=p.chest=0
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
act('Reset')
p.items['Glasses'].worn=True
for style, garments in figden.OUTFITS.items():
    p.outfit=style
    act('Outfit')
    assert {i.name for i in p.items if i.worn and figden.ASSETS[i.name]=='Clothing'}==garments
    assert p.items['Glasses'].worn and p.items['Crop'].worn
    assert garments.issubset(figden.icons.keys())
    act('Update')
    assert garments.issubset({ob['figden_part'] for ob in rig.children})
    assert all(not ob.data.validate() for ob in rig.children)
with tempfile.TemporaryDirectory() as d:
    p.selected='Dress'
    p.items['Dress'].fabric='Satin'
    act('Save asset',d+'/satin.json')
    p.items['Dress'].fabric='Cotton'
    act('Import asset',d+'/satin.json')
    assert p.items['Dress'].fabric=='Satin' and p.items['Shoes'].worn
    act('Update')
    dress=next(ob for ob in rig.children if ob['figden_part']=='Dress')
    shader=dress.active_material.node_tree.nodes.get('Principled BSDF')
    assert abs(shader.inputs['Roughness'].default_value-.25)<1e-5
    old=json.loads(figden.dump(p))
    old['items']=[i for i in old['items'] if i['name'] not in ('Hoodie','Boots','Shorts','Skirt')]
    for item in old['items']:
        del item['fabric']
    p.items['Boots'].worn=True
    figden.restore(p,old)
    assert not p.items['Boots'].worn and p.items['Dress'].fabric=='Default'
act('Reset')
for style in figden.STYLES:
    assert bpy.ops.figden.action(action='Hair',style=style)=={'FINISHED'}
    assert [s for s in figden.STYLES if p.items[s].worn]==[style]
    assert p.selected==style and style in figden.icons
    assert p.items['Brows'].worn and p.items['Lashes'].worn and p.items['Shirt'].worn
    act('Update')
    hair=next(o for o in rig.children if o['figden_part']==style)
    assert not hair.data.validate() and list(hair.vertex_groups.keys())==['head']
    start=coords(hair)
    head=rig.pose.bones['head']
    head.rotation_mode='XYZ'
    head.rotation_euler.y=.36
    bpy.context.view_layer.update()
    assert max((a-b).length for a,b in zip(start,coords(hair)))>.01
    head.rotation_euler.y=0
    bpy.context.view_layer.update()
with tempfile.TemporaryDirectory() as folder:
    locs=p.items['Locs']
    locs.volume=.81
    locs.texture=.24
    act('Save asset',folder+'/hair.json')
    locs.volume=.1
    bpy.ops.figden.action(action='Hair',style='Bun')
    act('Import asset',folder+'/hair.json')
    assert locs.worn and not p.items['Bun'].worn and abs(locs.volume-.81)<.001
    assert abs(locs.texture-.24)<.001
    bpy.ops.figden.action(action='Hair',style='')
    assert not any(p.items[s].worn for s in figden.STYLES) and p.items['Brows'].worn
    previous=json.loads(figden.dump(p))
    for row in previous['items']:
        del row['volume'], row['texture']
    figden.restore(p,previous)
    assert abs(locs.volume-.5)<.001 and abs(locs.texture-.6)<.001
# Test portable UV guide, packed base color and GLB material binding.
import xml.etree.ElementTree as ET
with tempfile.TemporaryDirectory() as folder:
    act('Skin UV',folder+'/guide.svg')
    assert ET.parse(folder+'/guide.svg').getroot().tag.endswith('svg')
    act('Make skin')
    image=bpy.data.images[p.skin_image]
    assert image.packed_file and tuple(image.size)==(1024,1024)
    p.skin_roughness=.43
    act('Update')
    p.format='GLB'
    act('Export',folder+'/texture.glb')
    with open(folder+'/texture.glb','rb') as stream:
        stream.seek(12)
        size,kind=struct.unpack('<I4s',stream.read(8))
        manifest=json.loads(stream.read(size))
    mat=next(m for m in manifest['materials'] if m['name'].startswith('Figden Skin'))
    pbr=mat['pbrMetallicRoughness']
    tex=manifest['textures'][pbr['baseColorTexture']['index']]
    assert 'bufferView' in manifest['images'][tex['source']]
    assert abs(pbr['roughnessFactor']-.43)<1e-4
    act('Clear image')
    assert not p.skin_image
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
# Check morph isolation, tracked values, playback and GLB weight animation.
def face_parts(arm):
    return {o.get('figden_part') or o.get('figden_animation_part'):o for o in arm.children if o.type=='MESH'}

original_face=face_parts(rig)
copy_face=face_parts(control)
assert original_face['Lip'].data.shape_keys != copy_face['Lip'].data.shape_keys
for arm in (rig,control):
    figden.select(bpy.context,arm)
    meshes=face_parts(arm)
    p.face_pose='Neutral'
    act('Face pose')
    for label in ("Enamel","Tongue"):
        rest=coords(meshes[label])
        p.face_pose="AA"
        act("Face pose")
        assert max((v-w).length for v,w in zip(rest,coords(meshes[label])))>.01
        p.face_pose="Neutral"
        act("Face pose")
    start=coords(meshes['White'])
    p.face_pose='Custom'
    p.look_x=p.look_z=0
    p.blink_left=1
    act('Face pose')
    moved=[(v-w).length for v,w in zip(start,coords(meshes['White']))]
    half=len(moved)//2
    assert max(moved[:half])<1e-5 and max(moved[half:])>.005
    p.blink_left=0
    p.look_x=-.7
    p.look_z=.4
    act('Face pose')
    iris=meshes['Iris'].data.shape_keys.key_blocks
    assert abs(iris['Look.R'].value-.7)<1e-5 and abs(iris['LookUp'].value-.4)<1e-5
    for p.face_pose in figden.face.PRESETS:
        act('Face pose')
    p.face_pose='Neutral'
    act('Face pose')
    assert max((v-w).length for v,w in zip(start,coords(meshes['White'])))<1e-5
for frame,expression in [(1,'Neutral'),(9,'OH'),(17,'Blink'),(25,'Smile')]:
    bpy.context.scene.frame_set(frame)
    p.face_pose=expression
    act('Key face')
bpy.context.scene.frame_set(9)
assert copy_face['Lip'].data.shape_keys.key_blocks['JawOpen'].value>.75
assert original_face['Lip'].data.shape_keys.key_blocks['JawOpen'].value==0
bpy.context.scene.frame_set(17)
assert copy_face['White'].data.shape_keys.key_blocks['Blink.R'].value==1
bpy.context.scene.frame_set(25)
assert copy_face['Lip'].data.shape_keys.key_blocks['Smile'].value==1
with tempfile.TemporaryDirectory() as folder:
    bpy.context.scene.frame_end=25
    p.format='GLB'
    act('Export',folder+'/expression.glb')
    with open(folder+'/expression.glb','rb') as stream:
        stream.seek(12)
        size,kind=struct.unpack('<I4s',stream.read(8))
        manifest=json.loads(stream.read(size))
    targets={key for m in manifest['meshes'] for key in m.get('extras',{}).get('targetNames',[])}
    assert {'JawOpen','Smile','Blink.L','Blink.R','Pucker'}<=targets,targets
    assert any(c['target']['path']=='weights' for a in manifest['animations'] for c in a['channels'])
figden.select(bpy.context,rig)
act('Key face')
try:
    figden.build(bpy.context,p,rig,figden.dump(p))
except ValueError as exc:
    assert 'animation' in str(exc)
else:
    raise AssertionError('Rebuild erased facial animation')
figden.unregister()
print('PASS')
