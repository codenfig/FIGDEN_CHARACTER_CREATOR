"""Native two-link IK and pose-mode tools for FIGDEN armatures."""
from mathutils import Vector, Matrix

IK = 'FIGDEN IK'


def chains():
    for side in ('.L','.R'):
        for link,end in [('forearm','hand'),('shin','foot')]:
            yield link+side, 'target_'+end+side


def edit_targets(edits, scale):
    for link,name in chains():
        target = edits.get(name) or edits.new(name)
        target.head = edits[link].tail
        target.tail = target.head + Vector((0,-.09*scale,0))
        target.use_deform = False


def configure(rig):
    for link,name in chains():
        constraints = rig.pose.bones[link].constraints
        if IK in constraints:
            continue
        ik = constraints.new('IK')
        ik.name = IK
        ik.target = rig
        ik.subtarget = name
        ik.chain_count = 2
        ik.use_stretch = False
        ik.influence = 0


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
            if ik:
                box.prop(ik,'influence',text=name,slider=True)
            else:
                box.label(text='Update character to add IK')
                break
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
