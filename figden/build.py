import bpy
import json
from . import garment, uv, face, controls, density
from mathutils import Vector, Euler
from .model import anatomy, geometry, ASSETS, STYLES, SLOTS

COLORS = dict(Enamel=(.79,.71,.58), Tongue=(.33,.046,.055), Iris=(.12,.048,.018), White=(.71,.68,.61), Dark=(.014,.008,.005), Lip=(.31,.069,.06))


FABRICS = {
    # roughness, sheen, bump strength, noise frequency
    'Cotton': (.81,.22,.19,260),
    'Denim': (.73,.15,.32,170),
    'Satin': (.25,.52,.045,320),
    'Leather': (.39,.035,.26,95),
}


def material(name, rgb, p, fabric='Default', texture=.6):
    mat = bpy.data.materials.new('Figden '+name)
    mat['figden'] = True
    mat.diffuse_color = (*rgb,1)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb,1)
    shader.inputs['Roughness'].default_value = .55
    if name in ('Enamel','Tongue','Iris'):
        shader.inputs['Roughness'].default_value = .3
    if name in ('Iris','White'):
        shader.inputs['Coat Weight'].default_value = .38
        shader.inputs['Coat Roughness'].default_value = .12
    if name in STYLES:
        shader.inputs['Anisotropic'].default_value = .35
        shader.inputs['Roughness'].default_value = .33+.26*texture
        shader.inputs['Sheen Weight'].default_value = .19
        strand = tree.nodes.new('ShaderNodeTexNoise')
        strand.location = (-700,80)
        strand.inputs['Scale'].default_value = 92
        strand.inputs['Detail'].default_value = 4
        bump = tree.nodes.new('ShaderNodeBump')
        bump.location = (-400,80)
        bump.inputs['Strength'].default_value = .24*texture
        bump.inputs['Distance'].default_value = .002
        tree.links.new(strand.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    if fabric in FABRICS:
        roughness, sheen, strength, frequency = FABRICS[fabric]
        shader.inputs['Roughness'].default_value = roughness
        shader.inputs['Sheen Weight'].default_value = sheen
        grain = tree.nodes.new('ShaderNodeTexNoise')
        grain.location = (-720,50)
        grain.inputs['Scale'].default_value = frequency
        grain.inputs['Detail'].default_value = 3
        bump = tree.nodes.new('ShaderNodeBump')
        bump.location = (-420,50)
        bump.inputs['Strength'].default_value = strength
        bump.inputs['Distance'].default_value = .00065
        tree.links.new(grain.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    if name == 'Skin':
        shader.inputs['Subsurface Weight'].default_value = .13
        shader.inputs['Subsurface Scale'].default_value = .004
        amount = getattr(p,'variation',.32)
        shader.inputs['Subsurface Radius'].default_value = (1.,.43,.24)
        pigment = tree.nodes.new('ShaderNodeTexNoise')
        pigment.location = (-820, 500)
        pigment.inputs['Scale'].default_value = 18
        pigment.inputs['Detail'].default_value = 5
        tint = tree.nodes.new('ShaderNodeValToRGB')
        tint.location = (-510, 500)
        for stop, sign in zip(tint.color_ramp.elements, (-1,1)):
            stop.position = .5+sign*.23
            stop.color = (*[min(1,c*(1+sign*amount*d)) for c,d in zip(rgb,(.21,.34,.38))],1)
        tree.links.new(pigment.outputs['Fac'],tint.inputs['Fac'])
        image_name = getattr(p,'skin_image','')
        if image_name:
            albedo = tree.nodes.new('ShaderNodeTexImage')
            albedo.image = bpy.data.images[image_name]
            albedo.location = (-480,800)
            tree.links.new(albedo.outputs['Color'],shader.inputs['Base Color'])
        else:
            tree.links.new(tint.outputs['Color'],shader.inputs['Base Color'])
        shader.inputs['Roughness'].default_value = getattr(p,'skin_roughness',.55)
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


def generate(p,animated=False):
    regions = {}
    active = {item.name:item for item in p.items if item.worn}
    chunks = {}
    islands = {}
    image_name = getattr(p,'skin_image','')
    if image_name and not bpy.data.images.get(image_name):
        raise ValueError('Load the selected skin image in Blender or clear the image field')
    scale = p.height/1.775
    for label,key,(verts,faces,groups) in geometry(p,active,neutral=animated):
        islands.setdefault(key,[]).extend(uv.charts(label,verts,faces))
        v,f,g = chunks.setdefault(key,([],[],{}))
        base = len(v)
        regions.setdefault(key,[]).append((label,base,base+len(verts)))
        v.extend(verts)
        f.extend(tuple(i+base for i in face) for face in faces)
        for bone,ids in groups.items():
            g.setdefault(bone,[]).extend(i+base for i in ids)
    custom_uv = {}
    for slot in SLOTS:
        if slot not in active:
            continue
        payload = p.custom if slot=='Custom' else getattr(active[slot],'binding','')
        if not payload:
            raise ValueError('Bind or import a mesh into '+slot+' first')
        custom = json.loads(payload)
        chunks[slot] = garment.fit(p,custom)
        if custom.get('uv'):
            custom_uv[slot] = custom['uv']
        else:
            islands[slot] = [(1,uv.circle(len(face))) for face in custom['faces']]
    colors = dict(COLORS,Skin=p.skin,Iris=getattr(p,'iris',COLORS['Iris']))
    for key,(verts,faces,groups) in chunks.items():
        if key in active:
            item = active[key]
            center = sum(map(Vector,verts),Vector())/len(verts)
            verts = [(Vector(v)-center)*item.size+center+Vector(item.offset) for v in verts]
            colors[key] = item.color
        mesh = bpy.data.meshes.new(key)
        mesh.from_pydata([Vector(v)*scale for v in verts],[],faces)
        mesh.update()
        clearance = getattr(active.get(key),'clearance',0)
        if clearance:
            normals = [v.normal.copy() for v in mesh.vertices]
            for vertex,normal in zip(mesh.vertices,normals):
                vertex.co += normal * clearance * scale
            mesh.update()
        if key in custom_uv:
            uv.apply(mesh,custom_uv[key])
        else:
            packed = uv.pack(islands[key])
            uv.apply(mesh,packed)
            if key=='Skin':
                # The core is first. Subdivision later turns all end caps into quads.
                u,v = zip(*packed[:len(islands[key][0][1])])
                atlas = (min(u),min(v),max(u),max(v))
        mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
        fabric = getattr(active.get(key),'fabric','Default')
        texture = getattr(active.get(key),'texture',.6)
        mesh.materials.append(material(key,colors[key],p,fabric,texture))
        obj = bpy.data.objects.new('FIGDEN '+key,mesh)
        obj['figden_part'] = key
        if key=='Skin':
            obj['figden_core_uv'] = atlas
        if animated:
            face.add_keys(obj,regions.get(key,()),scale,p)
        yield obj, groups


def build(context,p,rig,preset):
    scale = p.height/1.775
    if rig:
        for child in rig.children:
            if child.get('figden_part') and child.data.shape_keys:
                animation = child.data.shape_keys.animation_data
                if animation and (animation.action or animation.nla_tracks or animation.drivers):
                    raise ValueError('Rebuilding would erase shape key animation. Use New character instead.')
    parts = list(generate(p,animated=True))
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
                if parent.startswith('finger_'):
                    bone.use_connect = True
        controls.edit_targets(edits,scale)
    finally:
        bpy.ops.object.mode_set(mode='OBJECT')
    controls.configure(rig)
    for obj, groups in parts:
        mesh = obj.data
        rig.users_collection[0].objects.link(obj)
        obj.parent = rig
        for name,indices in groups.items():
            for i in indices:
                co = mesh.vertices[i].co
                weights = joint_weights(name, co.z, rig)
                if name.startswith('foot.'):
                    toe = 'toe'+name[-2:]
                    t = min(1,max(0,(-co.y/abs(rig.data.bones[toe].head_local.y)-.85)/.32))
                    if t:
                        weights = [(name,1-t),(toe,t)]
                for target, weight in weights:
                    if weight <= 0:
                        continue
                    group = obj.vertex_groups.get(target) or obj.vertex_groups.new(name=target)
                    group.add([i],weight,'REPLACE')
        if obj['figden_part']=='Skin':
            density.refine(context,obj,{'Standard':0,'Medium':1,'High':2}[p.density])
            face.skin_keys(obj,scale,p)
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
        for n in ['thigh','shin','foot','toe','upper_arm','forearm','hand']:
            for side in ('.L','.R'):
                b = edits[n+side]
                ref = src[n+side]
                b.head,b.tail = ref.head_local,ref.tail_local
        edits["spine"].head = src["pelvis"].head_local
        edits["spine.004"].head = edits["spine.003"].tail
    finally:
        bpy.ops.object.mode_set(mode='OBJECT')
    return meta


def joint_weights(name, z, rig):
    """Blend across limb joints using the same height bands for skin and cloth."""
    if name.startswith('finger_'):
        bone = rig.data.bones[name]
        # Crossfade adjacent phalanges at each joint.
        for a,b in [(bone.parent,bone)] + [(bone,c) for c in bone.children]:
            if not a.name.startswith('finger_'):
                continue
            radius = .25*min(a.length,b.length)
            dz = z-b.head_local.z
            if abs(dz)<radius:
                t = .5+.5*dz/radius
                return [(a.name,t),(b.name,1-t)]
        return [(name,1.)]
    if name.endswith(('.L', '.R')):
        side = name[-2:]
        for chain in (('upper_arm', 'forearm', 'hand'), ('thigh', 'shin', 'foot')):
            if name[:-2] not in chain:
                continue
            for upper, lower in zip(chain, chain[1:]):
                a, b = upper + side, lower + side
                joint = rig.data.bones[a].tail_local.z
                radius = min(rig.data.bones[a].length, rig.data.bones[b].length) * .25
                if name in (a, b) and abs(z - joint) < radius:
                    t = .5 + .5 * (z - joint) / radius
                    return [(a, t), (b, 1 - t)]
    return [(name, 1.0)]


def deform_weights(name, point, rig):
    """Map a source group to the corresponding Rigify deform chain."""
    if name == 'head':
        return [('DEF-spine.006', 1.0)]
    if name in ('pelvis', 'spine', 'chest'):
        names = ['DEF-spine', 'DEF-spine.001', 'DEF-spine.002', 'DEF-spine.003']
        centers = [rig.data.bones[n].center.z for n in names]
        for i in range(1, len(names)):
            if point.z <= centers[i]:
                t = max(0, (point.z - centers[i-1]) / (centers[i] - centers[i-1]))
                return [(names[i-1], 1-t), (names[i], t)]
        return [(names[-1], 1.0)]
    first = 'DEF-' + name
    second = first + '.001'
    if second not in rig.data.bones:
        return [(first, 1.0)]
    start = rig.data.bones[first].head_local
    axis = rig.data.bones[second].tail_local - start
    t = (point - start).dot(axis) / axis.length_squared
    blend = min(1, max(0, 2*t - .5))
    return [(first, 1-blend), (second, blend)]


def rigify_copy(context, source):
    """Keep the editable source intact and bind an independent animation copy."""
    meta = metarig(context, source)
    meta.location.x += 1.5
    context.view_layer.update()
    if bpy.ops.pose.rigify_generate() != {'FINISHED'}:
        raise ValueError('Rigify generation failed')
    control = meta.data.rigify_target_rig
    if not control:
        raise ValueError('Rigify returned no control rig')
    control.matrix_world = meta.matrix_world.copy()
    control['figden_animation'] = True
    context.view_layer.update()
    add_rigify_fingers(context,source,control)
    parts = [o for o in source.children if o.get('figden_part')]
    prepared = []
    for part in parts:
        bindings = {}
        for v in part.data.vertices:
            # Subdivision blends source groups that can map to the same DEF bone.
            combined = {}
            for g in v.groups:
                name = part.vertex_groups[g.group].name
                for target, weight in deform_weights(name, v.co, control):
                    bone = control.data.bones.get(target)
                    if not bone or not bone.use_deform:
                        raise ValueError('Missing Rigify deform bone ' + target)
                    if weight > 0:
                        combined[target] = combined.get(target,0.) + weight*g.weight
            for target,weight in combined.items():
                if weight>0:
                    bindings.setdefault(target, []).append((v.index,weight))
        prepared.append((part, bindings))
    for part, bindings in prepared:
        mesh = part.data.copy()
        if mesh.shape_keys:
            mesh.shape_keys.animation_data_clear()
        obj = bpy.data.objects.new('Animation ' + part['figden_part'], mesh)
        control.users_collection[0].objects.link(obj)
        obj.parent = control
        obj['figden_animation_part'] = part['figden_part']
        # Mesh copies retain deform data. Clear it before assigning the new names.
        obj.vertex_groups.clear()
        for name, weights in bindings.items():
            group = obj.vertex_groups.new(name=name)
            for index, weight in weights:
                group.add([index], weight, 'REPLACE')
        obj.modifiers.new('Rigify', 'ARMATURE').object = control
    select(context, control)
    return control


def add_rigify_fingers(context, source, control):
    """Add visible FK deform chains to the generated Basic Human armature."""
    fingers = [b for b in source.data.bones if b.name.startswith('finger_')]
    if not fingers:
        return
    select(context,control)
    collection = control.data.collections.new('FIGDEN Fingers')
    bpy.ops.object.mode_set(mode='EDIT')
    try:
        edits = control.data.edit_bones
        for ref in fingers:
            bone = edits.new('DEF-'+ref.name)
            bone.head, bone.tail = ref.head_local, ref.tail_local
            bone.parent = edits['DEF-'+ref.parent.name]
            bone.use_connect = ref.use_connect
            bone.use_deform = True
            collection.assign(bone)
    finally:
        bpy.ops.object.mode_set(mode='OBJECT')


GESTURES = {
    'Rest': (0,0,0,0,0),
    'Relaxed': (.15,.16,.22,.28,.33),
    'Grip': (.85,.91,.95,.95,.94),
    'Point': (.55,0,.88,.91,.94),
    'Victory': (.55,0,0,.9,.92),
}


def pose_hand(rig,p,key=False):
    """Pose only the selected hand chains in their own rest frames."""
    digits = ('thumb','index','middle','ring','little')
    curls = GESTURES.get(p.gesture) or tuple(getattr(p,'bend_'+d) for d in digits)
    prefix = 'DEF-' if rig.get('figden_animation') else ''
    changes = []
    for side,sign,label in [('.L',1,'Left'),('.R',-1,'Right')]:
        if p.hand_side not in ('Both',label):
            continue
        for digit,amount in zip(digits,curls):
            angles = (.6,.8) if digit=='thumb' else (.95,1.36,.84)
            for n,angle in enumerate(angles,1):
                bone = rig.pose.bones.get(f'{prefix}finger_{digit}.{n:02d}{side}')
                if not bone:
                    raise ValueError('Update the original character and recreate any pre-0.6 Rigify copy')
                spread = 0
                if p.gesture=='Victory' and n==1:
                    spread = {'index':-.16,'middle':.16}.get(digit,0)
                if digit=='thumb':
                    rotation = Euler((angle*amount,sign*.2*amount,0))
                else:
                    rotation = Euler((spread,sign*angle*amount,0))
                rest = bone.bone.matrix_local.to_3x3()
                changes.append((bone,(rest.inverted() @ rotation.to_matrix() @ rest).to_quaternion()))
    for bone,rotation in changes:
        bone.rotation_mode = 'QUATERNION'
        bone.rotation_quaternion = rotation
        if key:
            bone.keyframe_insert(data_path='rotation_quaternion',group=bone.name)
