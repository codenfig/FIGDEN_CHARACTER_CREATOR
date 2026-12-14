import bpy
import json
from . import garment
from mathutils import Vector, Euler
from .model import anatomy, geometry, ASSETS

COLORS = dict(White=(.92,.91,.84), Dark=(.014,.008,.005), Lip=(.34,.055,.053))


def material(name, rgb, p):
    mat = bpy.data.materials.new('Figden '+name)
    mat['figden'] = True
    mat.diffuse_color = (*rgb,1)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb,1)
    shader.inputs['Roughness'].default_value = .55
    if name == 'Skin':
        shader.inputs['Subsurface Weight'].default_value = .13
        shader.inputs['Subsurface Scale'].default_value = .004
        noise = tree.nodes.new('ShaderNodeTexNoise')
        noise.location = (-720,100)
        noise.inputs['Scale'].default_value = 420
        bump = tree.nodes.new('ShaderNodeBump')
        bump.location = (-460,100)
        bump.inputs['Strength'].default_value = .08+(p.age-18)*.004
        bump.inputs['Distance'].default_value = .0004
        tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    if name=='Earrings':
        shader.inputs['Metallic'].default_value = .85
    return mat


def select(context, obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    context.view_layer.objects.active = obj


def current(context):
    obj = context.object
    if obj and obj.get('figden_part'):
        obj = obj.parent
    return obj if obj and obj.get('figden_rig') else None


def remove_part(obj):
    mesh = obj.data
    mats = list(mesh.materials)
    bpy.data.objects.remove(obj, do_unlink=True)
    if not mesh.users:
        bpy.data.meshes.remove(mesh)
    for mat in mats:
        if mat and not mat.users and mat.get('figden'):
            bpy.data.materials.remove(mat)


def build(context,p,rig,preset):
    active = {item.name:item for item in p.items if item.worn}
    chunks = {}
    scale = p.height/1.775
    for label,key,(verts,faces,groups) in geometry(p,active):
        v,f,g = chunks.setdefault(key,([],[],{}))
        base = len(v)
        v.extend(verts)
        f.extend(tuple(i+base for i in face) for face in faces)
        for bone,ids in groups.items():
            g.setdefault(bone,[]).extend(i+base for i in ids)
    if 'Custom' in active:
        if not p.custom:
            raise ValueError('Bind or import a custom garment first')
        chunks['Custom'] = garment.fit(p,json.loads(p.custom))
    bones = dict((k,v) for k,v,_ in anatomy(p))['Bones']
    if rig is None:
        rig = bpy.data.objects.new('FIGDEN',bpy.data.armatures.new('FIGDEN'))
        context.collection.objects.link(rig)
        rig.location = context.scene.cursor.location
        rig['figden_rig'] = True
    select(context,rig)
    old = [o for o in rig.children if o.get('figden_part')]
    bpy.ops.object.mode_set(mode='EDIT')
    try:
        for name,(start,end,parent) in bones.items():
            edits = rig.data.edit_bones
            bone = edits.get(name) or edits.new(name)
            bone.head = Vector(start)*scale
            bone.tail = Vector(end)*scale
            if parent:
                bone.parent = edits[parent]
    finally:
        bpy.ops.object.mode_set(mode='OBJECT')
    colors = dict(COLORS,Skin=p.skin)
    for key,(verts,faces,groups) in chunks.items():
        if key in active:
            item = active[key]
            center = sum(map(Vector,verts),Vector())/len(verts)
            verts = [(Vector(v)-center)*item.size+center+Vector(item.offset) for v in verts]
            colors[key] = item.color
        mesh = bpy.data.meshes.new(key)
        mesh.from_pydata([Vector(v)*scale for v in verts],[],faces)
        mesh.update()
        mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
        mesh.materials.append(material(key,colors[key],p))
        obj = bpy.data.objects.new('FIGDEN '+key,mesh)
        rig.users_collection[0].objects.link(obj)
        obj.parent = rig
        obj['figden_part'] = key
        for name,indices in groups.items():
            obj.vertex_groups.new(name=name).add(indices,1,'REPLACE')
        obj.modifiers.new('Skeleton','ARMATURE').object = rig
    for obj in old:
        remove_part(obj)
    rig['preset'] = preset
    return rig


def pose(rig, option):
    for side,s in (('.L',1),('.R',-1)):
        for name,angle in [('upper_arm',1.22 if option=='T Pose' else .55 if option=='Wave' and s<0 else 0),
                           ('forearm',1.82 if option=='Wave' and s<0 else 0)]:
            bone = rig.pose.bones[name+side]
            rest = bone.bone.matrix_local.to_3x3()
            bone.rotation_mode = 'QUATERNION'
            bone.rotation_quaternion = (rest.inverted() @ Euler((0,-s*angle,0)).to_matrix() @ rest).to_quaternion()


def metarig(context,rig):
    if not hasattr(bpy.ops.object,'armature_basic_human_metarig_add'):
        raise ValueError('Enable Rigify in Preferences first')
    bpy.ops.object.armature_basic_human_metarig_add()
    meta = context.object
    meta.matrix_world = rig.matrix_world
    bpy.ops.object.mode_set(mode='EDIT')
    try:
        edits = meta.data.edit_bones
        src = rig.data.bones
        ratio = src['head'].tail_local.z/edits['spine.006'].tail.z
        scaled = [(b,b.head*ratio,b.tail*ratio) for b in edits]
        for b,start,end in scaled:
            b.head,b.tail = start,end
        for n in ['thigh','shin','foot','upper_arm','forearm','hand']:
            for side in ('.L','.R'):
                b = edits[n+side]
                ref = src[n+side]
                b.head,b.tail = ref.head_local,ref.tail_local
        edits["spine"].head = src["pelvis"].head_local
        edits["spine.004"].head = edits["spine.003"].tail
    finally:
        bpy.ops.object.mode_set(mode='OBJECT')
