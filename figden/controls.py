"""Native two-link IK and pose-mode tools for FIGDEN armatures."""
from math import atan2
from mathutils import Vector, Matrix, Quaternion

IK = 'FIGDEN IK'


def chains():
    for side in ('.L','.R'):
        for link,end in [('forearm','hand'),('shin','foot')]:
            yield link+side, 'target_'+end+side


def pole_name(link):
    return ('elbow' if link.startswith('forearm') else 'knee') + '_pole' + link[-2:]


def bend(start, joint, end):
    axis = (end-start).normalized()
    offset = joint-start
    return offset-axis*offset.dot(axis)


def switch(context, rig, link, use_ik):
    targets = dict(chains())
    bones = rig.pose.bones
    if link not in targets or pole_name(link) not in bones:
        raise ValueError('Update the original rig first')
    lower = bones[link]
    upper = lower.parent
    ik = lower.constraints[IK]
    update = context.view_layer.update
    update()
    if use_ik:
        offset = bend(upper.head,lower.head,lower.tail)
        if offset.length < 1e-5:
            raise ValueError('Bend the joint slightly before matching IK')
        target = bones[targets[link]]
        tip = bones[targets[link].removeprefix("target_")]
        tip_matrix = tip.matrix.copy()
        pole = bones[pole_name(link)]
        target.location += target.bone.matrix_local.to_3x3().inverted() @ (lower.tail-target.head)
        point = lower.head + offset.normalized() * (upper.length+lower.length)*.55
        pole.location += pole.bone.matrix_local.to_3x3().inverted() @ (point-pole.head)
        ik.influence = 1
        update()
        # Compensate for twist already present in the FK chain.
        axis = (lower.tail-upper.head).normalized()
        actual = bend(upper.head,lower.head,lower.tail)
        correction = atan2(axis.dot(actual.cross(offset)),actual.dot(offset))
        if abs(correction) > 1e-5:
            point = upper.head + Quaternion(axis,correction) @ (point-upper.head)
            pole.location += pole.bone.matrix_local.to_3x3().inverted() @ (point-pole.head)
        update()
        tip.matrix = tip_matrix
        update()
    else:
        matrices = [b.matrix.copy() for b in (upper,lower)]
        ik.influence = 0
        update()
        for bone,matrix in zip((upper,lower), matrices):
            bone.matrix = matrix
            update()


def edit_targets(edits, scale):
    for link,name in chains():
        target = edits.get(name) or edits.new(name)
        target.head = edits[link].tail
        target.tail = target.head + Vector((0,-.09*scale,0))
        target.use_deform = False
        pole = edits.get(pole_name(link)) or edits.new(pole_name(link))
        lower = edits[link]
        direction = bend(lower.parent.head,lower.head,lower.tail).normalized()
        pole.head = lower.head + direction*.34*scale
        pole.tail = pole.head + Vector((0,0,.085*scale))
        pole.use_deform = False


def configure(rig):
    for link,name in chains():
        constraints = rig.pose.bones[link].constraints
        ik = constraints.get(IK)
        if not ik:
            ik = constraints.new('IK')
            ik.name = IK
            ik.influence = 0
        ik.target = rig
        ik.subtarget = name
        ik.chain_count = 2
        ik.use_stretch = False
        ik.pole_target = rig
        ik.pole_subtarget = pole_name(link)
        lower = rig.data.bones[link]
        upper = lower.parent
        offset = bend(upper.head_local,lower.head_local,lower.tail_local)
        x,y,z = upper.matrix_local.to_3x3().transposed()
        ik.pole_angle = atan2(offset.dot(z),offset.dot(x))


def key_pose(rig):
    for bone in rig.pose.bones:
        rotation = {'QUATERNION':'rotation_quaternion','AXIS_ANGLE':'rotation_axis_angle'}.get(
            bone.rotation_mode,'rotation_euler')
        for path in ('location',rotation,'scale'):
            bone.keyframe_insert(data_path=path, group=bone.name)
        if IK in bone.constraints:
            bone.constraints[IK].keyframe_insert(data_path='influence',group=bone.name)


def reset(rig):
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
        if IK in bone.constraints:
            bone.constraints[IK].influence = 0


def panel(ui,rig,button,p):
    button(ui,'Exit pose','Return to Object Mode')
    if rig.get('figden_rig'):
        box = ui.box()
        box.label(text='IK influence · move target bones')
        for link,name in chains():
            ik = rig.pose.bones[link].constraints.get(IK)
            if ik and pole_name(link) in rig.pose.bones:
                box.prop(ik,'influence',text=name,slider=True)
                row = box.row(align=True)
                for action in ('Match IK','Match FK'):
                    op = row.operator('figden.action',text=action)
                    op.action = action
                    op.style = link
            else:
                box.label(text='Update character to add IK')
                break
        box = ui.box()
        box.label(text='Foot posing')
        box.prop(p,'foot_side',expand=True)
        box.prop(p,'foot_move',text='')
        box.prop(p,'foot_angle')
        button(box,'Foot step','Apply angle to current pose')
        button(ui,'Key body','Key body and IK')
        button(ui,'Reset body','Reset body and IK')
    else:
        ui.label(text='Use Rigify controls for body IK')
    ui.prop(p,'gesture')
    ui.prop(p,'hand_side')
    if p.gesture=='Custom':
        for digit in ('thumb','index','middle','ring','little'):
            ui.prop(p,'bend_'+digit,slider=True)
    button(ui,'Hands','Apply hand pose')
    button(ui,'KeyHands','Apply and key hand pose')
    ui.prop(p,'face_pose')
    if p.face_pose=='Custom':
        from .face import CHANNELS
        for channel in CHANNELS:
            ui.prop(p,channel,slider=True)
    button(ui,'Face pose','Apply expression')
    button(ui,'Key face','Apply and key expression')
