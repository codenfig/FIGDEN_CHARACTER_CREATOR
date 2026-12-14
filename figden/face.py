"""Morph targets for the procedural face. Distances use the reference body scale."""

CHANNELS = {
    'blink_left':'Blink.L', 'blink_right':'Blink.R', 'look_x':'Look horizontal',
    'look_z':'Look vertical', 'lift_brows':'BrowUp', 'grin':'Smile',
    'scowl':'Frown', 'open_mouth':'JawOpen', 'round_lips':'Pucker', 'wide_lips':'Stretch',
}
PRESETS = {
    'Neutral': {}, 'Smile': {'grin':1}, 'Frown': {'scowl':1},
    'Blink': {'blink_left':1,'blink_right':1},
    'Surprise': {'open_mouth':.85,'lift_brows':1,'round_lips':.43},
    'AA': {'open_mouth':1}, 'EE': {'wide_lips':1,'open_mouth':.24},
    'OH': {'round_lips':.85,'open_mouth':.79},
    'OO': {'round_lips':1,'open_mouth':.32},
    'MBP': {'round_lips':.22},
}
EYES = {'Eye','Iris','Limbal','Pupil','Catchlight','Lashes'}
MOUTH = {'Upper lip','Lower lip','Mouth','Lower teeth','Upper teeth','Tongue'}


def targets(values):
    weights = {label:values.get(k,0) for k,label in CHANNELS.items() if not k.startswith('look_')}
    for key,positive,negative in [('look_x','Look.L','Look.R'),('look_z','LookUp','LookDown')]:
        value = values.get(key,0)
        weights[positive],weights[negative] = max(0,value),max(0,-value)
    return weights


def add_keys(obj, regions, scale, p):
    """Group by vertex ranges because the Dark mesh contains both mouth and pupils."""
    keys = {}
    def move(name,i,x=0,y=0,z=0):
        if name not in keys:
            if not keys:
                obj.shape_key_add(name='Basis',from_mix=False)
            keys[name] = obj.shape_key_add(name=name,from_mix=False)
        point = keys[name].data[i]
        point.co.x += x*scale
        point.co.y += y*scale
        point.co.z += z*scale

    for label,start,end in regions:
        if label not in EYES | MOUTH | {'Brows'}:
            continue
        side = 1 if obj.data.vertices[start].co.x>0 else -1
        for i in range(start,end):
            x,y,z = obj.data.vertices[i].co/scale
            if label in EYES:
                blink = 'Blink.L' if side==1 else 'Blink.R'
                if label=='Lashes':
                    move(blink,i,z=-(.0071*(1+.24*p.eyes))*(1.001-((i-start)//3/12-1)**2)**.72)
                else:
                    move(blink,i,y=.022,z=1.624-z)
                if label in ('Iris','Limbal','Pupil','Catchlight'):
                    for key,d in [('Look.L',.006),('Look.R',-.006)]:
                        move(key,i,x=d,y=10*x*d+5*d*d)
                    move('LookUp',i,z=.0025)
                    move('LookDown',i,z=-.0025)
            elif label=='Brows':
                move('BrowUp',i,z=.009)
            elif label in MOUTH:
                u = x/(.028*(1+.26*p.mouth))
                falloff = max(0,1-u*u)**.72
                top = label=='Upper lip' or (label=='Mouth' and (i-start)%2==1)
                move('Smile',i,z=.009*u*u)
                move('Frown',i,z=-.009*u*u)
                opening = .004 if top else -.016
                depth = 0
                if label.endswith('teeth'):
                    row = (i-start)%3/2
                    edge = abs((i-start)//3-2)/2
                    if label=='Upper teeth':
                        opening = .004-(.006-.0009*edge**3)*(1-row)
                    else:
                        opening = -.016+(.0028-.0005*edge**3)*row
                    depth = -.0011
                elif label=='Tongue':
                    row = (i-start)%5/4
                    opening = -.014+.005*row*(1-(u/.69)**2)
                    depth = -.00087
                elif label=='Mouth':
                    depth = .0017
                move('JawOpen',i,y=depth,z=opening*falloff)
                move('Pucker',i,x=-.52*x,y=-.004-.004*u*u)
                move('Stretch',i,x=.22*x,y=.001*u*u)
    weights = targets(PRESETS[p.expression])
    for name,key in keys.items():
        key.value = weights.get(name,0)


def apply(rig,p,keyframe=False):
    values = {k:getattr(p,k) for k in CHANNELS} if p.face_pose=='Custom' else PRESETS[p.face_pose]
    weights = targets(values)
    blocks = []
    for child in rig.children:
        if not (child.get('figden_part') or child.get('figden_animation_part')):
            continue
        keys = child.data.shape_keys
        if keys:
            blocks.extend(k for k in keys.key_blocks if k.name in weights)
    if not any(k.name=='JawOpen' for k in blocks):
        raise ValueError('Update the original character and recreate older Rigify copies first')
    for block in blocks:
        block.value = weights[block.name]
        if keyframe:
            block.keyframe_insert(data_path='value',group='FIGDEN face')
