"""Profiles in metres. Front faces negative Y. Each row carries a bone binding."""
from math import sin, cos, pi

ASSETS = {
    'Custom':'Clothing', 'Shirt':'Clothing', 'Trousers':'Clothing', 'Dress':'Clothing',
    'Jacket':'Clothing', 'Shoes':'Clothing', 'Glasses':'Accessories',
    'Hat':'Accessories', 'Earrings':'Accessories', 'Crop':'Hair',
    'Bob':'Hair', 'Bun':'Hair', 'Brows':'Hair', 'Lashes':'Hair', 'Beard':'Hair'
}
DEFAULT = {'Shirt','Trousers','Shoes','Crop','Brows','Lashes'}


def anatomy(p):
    w = (1 + .22*p.weight + .1*p.muscle)
    f = float(p.form == 'Female')
    hip = .162*w*(1+.12*f+.14*p.hips)
    shoulder = .195*w*(1-.09*f+.13*p.shoulders)
    leg = .88+.08*p.legs
    neck = 1.49
    bones = {'pelvis':((0,0,leg-.08),(0,0,leg+.1),None),
             'spine':((0,0,leg+.1),(0,0,1.26),'pelvis'),
             'chest':((0,0,1.26),(0,0,neck),'spine'),
             'head':((0,0,neck),(0,0,1.76),'chest')}
    # x, y, z, horizontal radius, depth radius, bone
    torso = [(0,0,z,a,b*w,k) for z,a,b,k in [
        (leg-.065,hip*.6,.078,'pelvis'),(leg,hip,.113,'pelvis'),
        (leg+.07,hip,.11,'pelvis'),(1.09,.136*w-.02*f,.092,'spine'),
        (1.18,.15*w,.102,'spine'),(1.29,shoulder*.89,.112+.018*f,'chest'),
        (1.38,shoulder,.102,'chest'),(1.414,shoulder,.079,'chest'),
        (1.445,.09,.059,'chest'),(1.46,.054,.051,'chest')]]
    yield 'Torso',torso,True
    yield 'Neck',[(0,0,z,.052,.05,k) for z,k in [(1.4,'chest'),(1.49,'head'),(1.57,'head')]],True
    for s,side in [(-1,'.R'),(1,'.L')]:
        x = s*hip*.51
        knee = leg*.54
        a,b,c = [n+side for n in ('thigh','shin','foot')]
        bones[a]=((x,0,leg),(x,-.012,knee),'pelvis')
        bones[b]=(bones[a][1],(x,0,.09),a)
        bones[c]=(bones[b][1],(x,-.16,.04),b)
        yield 'Leg'+side,[(x,y,z,r*w,r*w*d,k) for z,y,r,d,k in [
            (.06,0,.038,1,b),(.135,0,.036,1,b),(.30,.009,.059,1.1,b),
            (knee,-.012,.052,1,b),(knee+.055,-.009,.055,1,a),
            (leg-.16,0,.076,1.12,a),(leg-.04,0,.082,1.18,a),(leg+.025,0,.069,1.15,a)]],True
        yield 'Foot'+side,[(x,y,z,r*w,d,c) for z,y,r,d in [
            (.008,-.065,.052,.126),(.045,-.065,.053,.126),(.077,-.04,.048,.094),(.116,0,.038,.042)]],True
        x = s*shoulder
        u,v,h = [n+side for n in ('upper_arm','forearm','hand')]
        bones[u]=((x,0,1.38),(x+s*.11,0,1.12),'chest')
        bones[v]=(bones[u][1],(x+s*.18,-.035,.88),u)
        bones[h]=(bones[v][1],(x+s*.205,-.055,.71),v)
        yield 'Arm'+side,[(x+s*dx,y,z,r*w,r*w*1.11,k) for z,dx,y,r,k in [
            (.86,.18,-.035,.027,v),(.96,.16,-.02,.038,v),(1.04,.135,-.01,.05,v),
            (1.12,.11,0,.044,v),(1.17,.09,0,.048,u),(1.26,.058,0,.06+.013*p.muscle,u),
            (1.36,.016,0,.067,u),(1.405,0,0,.056,u),(1.426,-.014,0,.024,u)]],True
        yield 'Palm'+side,[(x+s*dx,-.045,z,r,d,h) for z,dx,r,d in [
            (.78,.2,.019,.039),(.82,.19,.025,.047),(.89,.18,.023,.029)]],True
        for i in range(4):
            yield 'Finger'+side,[(x+s*dx,-.077+.021*i,z,r,r,h) for z,dx,r in [
                (.702+.009*abs(1-i),.216,.006),(.745,.208,.01),(.796,.195,.011)]],True
        yield 'Thumb'+side,[(x+s*dx,y,z,r,r,h) for dx,y,z,r in [
            (.17,-.112,.777,.009),(.174,-.092,.81,.014),(.18,-.067,.84,.016)]],True
    yield 'Bones',bones,None


def surface(rows, closed, count):
    verts, faces, groups = [],[],{}
    for j,(x,y,z,a,b,key) in enumerate(rows):
        for i in range(count):
            t = 2*pi*i/count
            index = len(verts)
            groups.setdefault(key,[]).append(index)
            verts.append((x+a*cos(t),y+b*sin(t),z))
            if j:
                nxt = j*count+(i+1)%count
                faces.append((index-count,nxt-count,nxt,index))
    if closed:
        faces.extend([tuple(reversed(range(count))),tuple(range(len(verts)-count,len(verts)))])
    return verts,faces,groups


def geometry(p, items):
    parts = {name:rows for name,rows,_ in anatomy(p)}
    bones = parts.pop('Bones')
    for name,rows in parts.items():
        yield name,'Skin',surface(rows,True,p.detail)
    def shell(name,part,sl,pad,depth=0):
        rows = [(x,y,z,a+pad,b+pad+depth,k) for x,y,z,a,b,k in parts[part][sl]]
        return name,name,surface(rows,False,p.detail)
    for name in sorted(items):
        pad = p.ease
        if name in ('Shirt','Dress','Jacket'):
            pad += {'Shirt':.012,'Dress':.025,'Jacket':.045}[name]
            rows = parts['Torso'][1:-1]
            if name=='Dress':
                rows = [(0,0,z,parts['Torso'][1][3]+r,.15,'pelvis') for z,r in [(.52,.09),(.69,.055)]]+rows
            parts['Top']=rows
            yield shell(name,'Top',slice(None),pad)
            for side in ('.L','.R'):
                yield shell(name,'Arm'+side,slice(1 if name=='Jacket' else 5,None),pad)
        if name in ('Trousers','Shoes'):
            for side in ('.L','.R'):
                if name=='Trousers':
                    yield shell(name,'Leg'+side,slice(1,None),.009+pad)
                else:
                    rows = [(x,y,z*1.16-.007,a+.01+pad,b+.012+pad,k) for x,y,z,a,b,k in parts['Foot'+side]]
                    yield name,name,surface(rows,True,p.detail)
            if name=='Trousers':
                yield shell(name,'Torso',slice(0,3),.008+pad)
    def oval(label,mat,x,y,z,a,b,c):
        rows = [(x,y,z+c*sin(t),a*cos(t),b*cos(t),'head') for t in
                (-1.54,-1.2,-.78,-.4,0,.4,.78,1.2,1.54)]
        return label,mat,surface(rows,True,p.detail)
    jaw = .073+.017*p.jaw
    yield 'Head','Skin',surface([(0,y,z,a,b,'head') for z,y,a,b in [
        (1.503,-.046,.032,.036),(1.53,-.023,jaw,.077),(1.59,-.009,.091,.1),
        (1.64,0,.095,.108),(1.7,.004,.092,.101),(1.75,.006,.068,.078),
        (1.77,.006,.038,.042),(1.775,0,.012,.014)]],True,p.detail)
    yield oval('Nose','Skin',0,-.108,1.599,.015+.005*p.nose,.018+.007*p.nose,.028)
    smile = {'Smile':1,'Neutral':0,'Frown':-1,'Blink':0}[p.expression]
    for i in range(-5,6):
        yield oval('Lip','Lip',i*.005*(1+.26*p.mouth),-.106+.00026*i*i,
                   1.557+.00037*i*i*smile,.005,.005,.0045)
    for s in (-1,1):
        x = s*(.039+.008*p.spacing)
        yield oval('Ear','Skin',s*.094,0,1.599,.016,.019,.032)
        r = .012*(1+.28*p.eyes)
        if p.expression!='Blink':
            yield oval('Eye','White',x,-.1,1.626,.019,.009,r)
            yield oval('Iris','Dark',x,-.109,1.626,.007,.003,r*.78)
            yield oval('Light','White',x-.002,-.112,1.63,.002,.001,.002)
        else:
            yield oval('Lid','Dark',x,-.103,1.626,.019,.003,.0015)
        for name,z in [('Brows',1.652+.006*p.brow),('Lashes',1.626+r*.81)]:
            if name in items and (name!='Lashes' or p.expression!='Blink'):
                yield oval(name,name,x,-.103,z,.023,.005,.004 if name=='Brows' else .0018)
        if 'Earrings' in items:
            yield oval('Earrings','Earrings',s*.101,-.01,1.566,.008,.008,.014)
        if 'Glasses' in items:
            for i in range(32):
                t = i*pi/16
                yield oval('Glasses','Glasses',x+.033*cos(t),-.129,1.626+.026*sin(t),.004,.003,.0035)
            yield oval('Glasses','Glasses',s*.084,-.06,1.63,.004,.074,.004)
        if 'Bob' in items:
            yield oval('Bob','Bob',s*.09,.012,1.594,.026,.078,.126)
    if 'Glasses' in items:
        yield oval('Glasses','Glasses',0,-.129,1.632,.017,.003,.003)
    if 'Beard' in items:
        yield oval('Beard','Beard',0,-.064,1.519,.066,.043,.037)
    for name in ('Crop','Bob','Bun'):
        if name in items:
            yield name,name,surface([(0,.003,z,a,b,'head') for z,a,b in [
                (1.668,.099,.111),(1.705,.101,.114),(1.746,.085,.096),
                (1.776,.058,.065),(1.792,.012,.014)]],True,p.detail)
            yield oval(name,name,0,.064,1.65,.087,.064,.13 if name=='Bob' else .09)
            if name=='Bun':
                yield oval(name,name,0,.107,1.741,.064,.068,.064)
    if 'Hat' in items:
        yield oval('Hat','Hat',0,.004,1.743,.116,.126,.079)
        yield oval('Hat','Hat',0,0,1.706,.165,.172,.009)
