"""Original wardrobe profiles, in reference metres with Z up."""
from math import cos, pi

STYLES = {
    'Turtleneck': ('Cotton',(.065,.16,.24)),
    'Puffer Vest': ('Default',(.64,.16,.028)),
    'Trench Coat': ('Cotton',(.46,.28,.13)),
    'Tunic': ('Satin',(.018,.33,.28)),
    'Flared Jeans': ('Denim',(.045,.085,.19)),
    'Cargo Pants': ('Cotton',(.14,.18,.076)),
    'Maxi Skirt': ('Satin',(.34,.028,.09)),
    'Scarf': ('Cotton',(.62,.062,.045)),
}
LOOKS = {
    'Autumn': {'Turtleneck','Flared Jeans','Shoes'},
    'Expedition': {'Puffer Vest','Shirt','Cargo Pants','Boots'},
    'Promenade': {'Trench Coat','Scarf','Trousers','Boots'},
    'Garden': {'Tunic','Flared Jeans','Shoes'},
    'Gallery': {'Turtleneck','Maxi Skirt','Shoes'},
}


def garments(name,parts,p,surface,items):
    count = max(32,p.detail*2)
    torso = parts['Torso']
    ease = p.ease
    _,_,hip,w,d,_ = torso[1]

    def expand(rows,gap):
        return [(x,y,z,a+gap,b+gap,k) for x,y,z,a,b,k in rows]

    def ring(row,height,extra):
        x,y,z,a,b,k = row
        return [(x,y,z+h,a+e,b+e,k) for h,e in
                [(0,0),(.002,extra),(height-.002,extra),(height,0)]]

    if name=='Scarf':
        rows = [(0,0,z,a+ease,b+ease,'chest') for z,a,b in [
            (1.414,.145,.127),(1.433,.157,.136),(1.458,.127,.121),
            (1.462,.119,.113),(1.473,.127,.118),(1.494,.105,.098),(1.498,.07,.071)]]
        yield surface(rows,False,count)
        for sign,drop in [(-1,.09),(1,0)]:
            tail = [(sign*x,-y-ease,z,.037,.009,'chest') for x,y,z in [
                (.074,.201,1.21-drop),(.074,.202,1.22-drop),(.064,.202,1.29),
                (.054,.185,1.38),(.047,.162,1.421),(.041,.114,1.465)]]
            yield surface(tail,True,16)
        return

    if name=='Maxi Skirt':
        rows = [(0,0,z,w+ease+r,d+ease+r*.66,'pelvis') for z,r in [
            (.145,.195),(.155,.196),(.19,.181),(.36,.135),(.54,.095),
            (hip-.14,.063),(hip,.042),(hip+.065,.037),(hip+.095,.031)]]
        n = max(96,count*2)
        verts,faces,groups = surface(rows,False,n)
        for i,(x,y,z) in enumerate(verts):
            wave = 1+.044*cos(12*2*pi*i/n)*max(0,(hip-z)/hip)
            verts[i] = x*wave,y*wave,z
        yield verts,faces,groups
        yield surface(ring(rows[-2],.03,.005),False,count)
        return

    if name in ('Flared Jeans','Cargo Pants'):
        cargo = name=='Cargo Pants'
        gap = ease+(.018 if cargo else .01)
        yield surface(expand(torso[:3],gap),False,count)
        yield surface(ring(expand(torso[2:3],gap)[0],.022,.004),False,count)
        for side,sign in [('.L',1),('.R',-1)]:
            leg = parts['Leg'+side]
            x,y,z,a,b,k = leg[1]
            cuff = .016 if cargo else .038
            rows = [(x,y,h,a+gap+r,b+gap+r,k) for h,r in
                    [(.11,cuff),(.12,cuff+.003),(.15,cuff),(.235,cuff*.7)]]
            if cargo and 'Boots' in items:
                rows = [(x,y,h,a+ease+r,b+ease+r,k) for h,r in
                        [(.195,.017),(.23,.021),(.254,.025),(.267,.042)]]
            rows.extend(expand(leg[2:],gap))
            yield surface(rows,False,count)
            if cargo:
                x,y,z,a,b,k = rows[-3]
                for base,height,width in [(-.115,.112,.022),(-.029,.037,.027)]:
                    pocket = [(x+sign*(a-.005),y,z+base+dz,width*f,.067*f,k)
                              for dz,f in [(0,.74),(.007,1),(height-.006,1),(height,.86)]]
                    yield surface(pocket,True,16)
        return

    coat = name=='Trench Coat'
    vest = name=='Puffer Vest'
    tunic = name=='Tunic'
    gap = ease+{'Turtleneck':.016,'Puffer Vest':.048,'Trench Coat':.051,'Tunic':.031}[name]
    rows = expand(torso[1:9],gap)
    if coat or tunic:
        bottom = hip-(.27 if coat else .14)
        rows = [(0,0,bottom+h,w+gap+r,d+gap+r*.65,'pelvis')
                for h,r in [(0,.078),(.009,.079),(.06,.061)]]+rows
    yield surface(rows,False,count)
    yield surface(ring(rows[0],.024,.004),False,count)
    if vest:
        for lo,hi in zip(rows,rows[1:]):
            if hi[2]-lo[2]<.04:
                continue
            padded = []
            for t,r in [(0,.001),(.16,.011),(.5,.017),(.84,.011),(1,.001)]:
                a,b,z = [lo[i]+t*(hi[i]-lo[i]) for i in (3,4,2)]
                padded.append((0,0,z,a+r,b+r,lo[5] if t<.5 else hi[5]))
            yield surface(padded,False,count)
    if tunic:
        yield surface([rows[-1],(0,0,1.45,.083+ease,.067+ease,'chest'),
                       (0,0,1.455,.078+ease,.063+ease,'chest')],False,count)
    else:
        top = 1.504 if name=='Turtleneck' else 1.479
        collar = [rows[-1]]+[(0,0,z,r+ease,r*.9+ease,'chest') for z,r in [
            (1.46,.077),(top-.008,.078),(top,.082),(top+.001,.067)]]
        yield surface(collar,False,count)
    if coat or vest:
        yield surface([(0,-b-(.022 if vest else .004),z,.007,.006,k)
                       for x,y,z,a,b,k in rows],True,10)
    if coat:
        yield surface(ring(expand(torso[3:4],gap+.012)[0],.047,.005),False,count)
        for sign in (-1,1):
            for row in rows[4:10]:
                _,_,z,a,b,k = row
                yield surface([(sign*.047,-b+.003,z+dz,r,.006,k)
                               for dz,r in [(-.01,.002),(0,.011),(.01,.002)]],True,10)
    if not vest:
        for side in ('.L','.R'):
            arm = parts['Arm'+side]
            sleeve = expand(arm[2 if tunic else 0:],gap)
            x,y,z,a,b,k = sleeve[-1]
            sleeve.append((x,y,z+.014,.004,.004,k))
            yield surface(sleeve,False,count)
            yield surface(ring(sleeve[0],.029,.006),False,count)


FILTERS = {
    'Tops': {'Shirt','Turtleneck','Tunic'},
    'Outerwear': {'Jacket','Hoodie','Puffer Vest','Trench Coat','Scarf'},
    'Bottoms': {'Trousers','Shorts','Flared Jeans','Cargo Pants'},
    'Dresses and skirts': {'Dress','Skirt','Maxi Skirt'},
    'Footwear': {'Shoes','Boots'},
}


def visible(name,category,kind):
    if category in FILTERS:
        return name in FILTERS[category]
    return category in ('All',kind)
