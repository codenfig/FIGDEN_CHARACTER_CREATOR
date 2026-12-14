"""Incremental native foot poses using the current foot's local axes."""
from mathutils import Matrix, Vector
from .controls import IK, switch

MOVES = ['Heel lift','Toe lift','Toe pivot','Bank']


def pose(context,rig,p):
    side = '.L' if p.foot_side=='Left' else '.R'
    bones = rig.pose.bones
    names = [n+side for n in ('foot','toe','shin','target_foot','knee_pole')]
    if not all(n in bones for n in names):
        raise ValueError('Update the original rig first')
    foot,toe,shin,target,pole = [bones[n] for n in names]
    update = context.view_layer.update
    update()
    angle = p.foot_angle
    move = p.foot_move
    ik = shin.constraints[IK]
    start = ik.influence
    saved = [(b,b.matrix_basis.copy()) for b in (target,pole,foot,toe)]
    original = foot.matrix.copy()
    digits = toe.matrix.copy()
    frame = original @ foot.bone.matrix_local.inverted()
    ankle = foot.bone.head_local
    scale = ankle.z/.09
    axis = 'X'
    if move=='Heel lift':
        pivot = toe.head.copy()
    elif move=='Toe lift':
        pivot = frame @ Vector((ankle.x,.05*scale,0))
        angle = -angle
    elif move=='Toe pivot':
        pivot = toe.tail.copy()
        axis = 'Z'
    else:
        axis = 'Y'
        if side=='.R':
            angle = -angle
        edge = .05 if angle>0 else -.05
        pivot = frame @ Vector((ankle.x+edge*scale,-.07*scale,0))
    direction = frame.to_quaternion() @ Vector({'X':(1,0,0),'Y':(0,1,0),'Z':(0,0,1)}[axis])
    turn = Matrix.Translation(pivot) @ Matrix.Rotation(angle,4,direction) @ Matrix.Translation(-pivot)
    goal = turn @ original
    try:
        if start < 1:
            switch(context,rig,'shin'+side,True)
        target.matrix = Matrix.Translation(goal.translation-target.head) @ target.matrix
        update()
        if (shin.tail-goal.translation).length > .0005*scale:
            raise ValueError('Ankle out of reach. Bend the knee or reduce the angle.')
        foot.matrix = goal
        update()
        if move=='Heel lift':
            toe.matrix = digits
            update()
    except Exception:
        ik.influence = start
        for bone,matrix in saved:
            bone.matrix_basis = matrix
        update()
        raise
