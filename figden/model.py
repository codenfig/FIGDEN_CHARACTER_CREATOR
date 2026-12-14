"""Profiles in metres. Front faces negative Y. Each row carries a bone binding."""
from math import sin, cos, pi, exp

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


def core(p, torso):
    """Continuous trunk and head, with cheek, orbital and nasal relief."""
    jaw = .068 + .012*p.jaw
    profile = [
        (1.478,0,.049,.049),(1.497,.001,.048,.05),
        (1.505,-.014,.05,.067),(1.516,-.018,.056,.081),
        (1.532,-.014,jaw,.09),(1.554,-.012,.077+.006*p.jaw,.094),
        (1.582,-.008,.087,.099),(1.608,-.005,.092,.103),
        (1.635,.001,.094,.108),(1.666,.003,.094,.108),
        (1.7,.006,.091,.102),(1.733,.009,.079,.087),
        (1.755,.009,.059,.067),(1.77,.009,.033,.037),
        (1.775,.009,.008,.009)]
    rows = list(torso)
    for i,(z,y,a,b) in enumerate(profile):
        if i:
            z0,y0,a0,b0 = profile[i-1]
            steps = max(1,round((z-z0)/.004))
            for j in range(1, steps):
                t = j/steps
                rows.append((0,y0+t*(y-y0),z0+t*(z-z0),a0+t*(a-a0),b0+t*(b-b0),'head'))
        rows.append((0,y,z,a,b,'head'))
    count = max(48,4*p.detail)
    verts,faces,groups = surface(rows,True,count)
    for i in range(len(torso)*count,len(verts)):
        x,y,z = verts[i]
        if y >= 0 or z < 1.51:
            continue
        def relief(cx,cz,rx,rz):
            return exp(-((abs(x)-cx)/rx)**2-((z-cz)/rz)**2)
        depth = (.022+.006*p.nose)*relief(0,1.591,.013+.003*p.nose,.014)
        depth += .011*relief(0,1.61,.012,.029)
        depth += .009*relief(.012,1.585,.007,.007)
        depth += .006*relief(.049,1.599,.024,.021)
        depth += .005*relief(.037,1.642,.03,.013)
        depth -= .004*relief(.037,1.623,.026,.013)
        depth += .003*relief(0,1.554,.031,.019)
        verts[i] = (x,y-depth,z)
    return verts,faces,groups


def ribbon(fn, segments=24, width=6):
    """Open curved patch, from left to right and bottom to top."""
    vertices,faces = [],[]
    for i in range(segments+1):
        u = 2*i/segments-1
        for j in range(width+1):
            vertices.append(fn(u,2*j/width-1))
            if i and j:
                k = len(vertices)-1
                faces.append((k-width-2,k-1,k,k-width-1))
    return vertices,faces,{'head':list(range(len(vertices)))}


def features(p,items,oval):
    smile = {'Smile':1,'Frown':-1}.get(p.expression,0)
    def lips(u,v):
        x = u*.028*(1+.26*p.mouth)
        taper = (1.001-u*u)**.7
        arc = .009*smile*u*u
        height = .006 if v<0 else .004+.002*exp(-((abs(u)-.3)/.22)**2)
        return (x,-.11+6*x*x-.004*(1-v*v)*taper,1.555+arc+v*height*taper)
    yield 'Lips','Lip',ribbon(lips)
    def seam(u,v):
        x,y,z = lips(u,0)
        return x,y-.0003,z+.0007*v*(1.01-u*u)
    yield 'Mouth','Dark',ribbon(seam,24,1)
    for s in (-1,1):
        yield oval('Ear','Skin',s*.092,.002,1.599,.014,.018,.029)
        yield oval('Nostril','Dark',s*.01,-.123,1.583,.0036,.002,.0017)
        center = s*(.036+.007*p.spacing)
        r = .009*(1+.24*p.eyes)
        blink = p.expression=='Blink'
        def eye(u,v):
            x = center+.02*u
            arc = (1.001-u*u)**.72
            z = 1.624+.0015*s*u + (0 if blink else r*arc*v)
            return x,-.109+5*x*x-.005*arc*(1-v*v),z
        if not blink:
            yield 'Eye','White',ribbon(eye)
            y = -.114+5*center*center
            yield oval('Iris','Iris',center,y,1.624,.0078,.002,r*.95)
            yield oval('Pupil','Dark',center,y-.002,1.624,.0038,.001,r*.55)
            yield oval('Catchlight','White',center-.002,y-.003,1.627,.0016,.0008,.0016)
        def lid(u,v):
            x,y,z = eye(u,1)
            return x,y-.001,z+.0013*v*(1.01-u*u)**.4
        if blink or 'Lashes' in items:
            yield 'Lashes','Dark' if blink else 'Lashes',ribbon(lid,24,2)
        if 'Brows' in items:
            def brow(u,v):
                x = center+.025*u
                z = 1.645+.006*p.brow+.005*(1-(u-.18*s)**2)
                return x,-.115+5*x*x,z+.0035*v*(1.01-u*u)**.5
            yield 'Brows','Brows',ribbon(brow,24,2)


def geometry(p, items, reference=False):
    parts = {name:rows for name,rows,_ in anatomy(p)}
    bones = parts.pop('Bones')
    for name,rows in parts.items():
        if not reference and name=='Torso':
            yield 'Core','Skin',core(p,rows)
        elif reference or name!='Neck':
            yield name,'Skin',surface(rows,True,p.detail)
    def shell(name,part,sl,pad,depth=0):
        rows = [(x,y,z,a+pad,b+pad+depth,k) for x,y,z,a,b,k in parts[part][sl]]
        return name,name,surface(rows,False,p.detail)
    for name in sorted(items):
        pad = p.ease
        if name in ('Shirt','Dress','Jacket'):
            pad += {'Shirt':.012,'Dress':.025,'Jacket':.045}[name]
            rows = parts['Torso'][1:-1]
            # Turn the neckline inwards and finish the lower edge with a folded hem.
            rows += [(0,0,1.452,.072,.058,'chest'),(0,0,1.457,.071,.057,'chest'),
                     (0,0,1.457,.066,.053,'chest')]
            if name=='Dress':
                rows = [(0,0,z,parts['Torso'][1][3]+r,.15,'pelvis') for z,r in [(.52,.09),(.69,.055)]]+rows
            x,y,z,a,b,k = rows[0]
            rows = [(x,y,z-.004,a-.004,b-.004,k),(x,y,z-.004,a+.002,b+.002,k),
                    (x,y,z+.008,a+.002,b+.002,k)] + rows[1:]
            parts['Top']=rows
            yield shell(name,'Top',slice(None),pad)
            for side in ('.L','.R'):
                sleeve = parts['Arm'+side][1 if name=='Jacket' else 5:]
                x,y,z,a,b,k = sleeve[-1]
                parts['Sleeve'] = sleeve + [(x,y,z+.007,a*.66,b*.66,k),
                                            (x,y,z+.011,-pad+.002,-pad+.002,k)]
                yield shell(name,'Sleeve',slice(None),pad)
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
    if reference:
        jaw = .073+.017*p.jaw
        yield 'Head','Skin',surface([(0,y,z,a,b,'head') for z,y,a,b in [
            (1.503,-.046,.032,.036),(1.53,-.023,jaw,.077),(1.59,-.009,.091,.1),
            (1.64,0,.095,.108),(1.7,.004,.092,.101),(1.75,.006,.068,.078),
            (1.77,.006,.038,.042),(1.775,0,.012,.014)]],True,p.detail)
        yield oval('Nose','Skin',0,-.108,1.599,.015+.005*p.nose,.018+.007*p.nose,.028)
        for s in (-1,1):
            yield oval('Ear','Skin',s*.094,0,1.599,.016,.019,.032)
        return
    yield from features(p,items,oval)
    for s in (-1,1):
        x = s*(.036+.007*p.spacing)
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
            cap = surface([(0,.003,z,a,b,'head') for z,a,b in [
                (1.668,.099,.111),(1.705,.101,.114),(1.725,.095,.107),(1.746,.085,.096),
                (1.763,.072,.081),(1.776,.058,.065),(1.786,.039,.044),(1.792,.012,.014)]],True,2*p.detail)
            verts,faces,groups = cap
            for i in range(2*p.detail):
                x,y,z = verts[i]
                verts[i] = (x,y,z-.027*(1+sin(i*pi/p.detail))+.007*sin(i*pi*4/p.detail))
            yield name,name,cap
            yield oval(name,name,0,.064,1.65,.087,.064,.13 if name=='Bob' else .09)
            if name=='Bun':
                yield oval(name,name,0,.107,1.741,.064,.068,.064)
    if 'Hat' in items:
        yield oval('Hat','Hat',0,.004,1.743,.116,.126,.079)
        yield oval('Hat','Hat',0,0,1.706,.165,.172,.009)
