"""Profiles in metres. Front faces negative Y. Each row carries a bone binding."""
from math import sin, cos, pi, exp

if __package__:
    from . import collection
else:
    import collection

ASSETS = {
    'Custom':'Clothing', 'Shirt':'Clothing', 'Trousers':'Clothing', 'Dress':'Clothing',
    'Jacket':'Clothing', 'Shoes':'Clothing', 'Glasses':'Accessories',
    'Hat':'Accessories', 'Earrings':'Accessories', 'Crop':'Hair',
    'Hoodie':'Clothing', 'Shorts':'Clothing', 'Skirt':'Clothing', 'Boots':'Clothing',
    'Afro':'Hair', 'Twin Puffs':'Hair', 'Locs':'Hair',
    'Bob':'Hair', 'Bun':'Hair', 'Brows':'Hair', 'Lashes':'Hair', 'Beard':'Hair'
}
SLOTS = ('Custom','Custom 2','Custom 3','Custom 4')
# Append the extra slots so old enum indices still reference the same items.
ASSETS.update({key:'Clothing' for key in SLOTS[1:]})
ASSETS.update(dict.fromkeys(collection.STYLES,'Clothing'))
OUTFITS = {
    'Everyday': {'Shirt','Trousers','Shoes'},
    'Weekend': {'Hoodie','Shorts','Shoes'},
    'Campus': {'Shirt','Skirt','Boots'},
    'Trail': {'Jacket','Trousers','Boots'},
    'Evening': {'Dress','Shoes'},
}
OUTFITS.update(collection.LOOKS)
DEFAULT = {'Shirt','Trousers','Shoes','Crop','Brows','Lashes'}


def anatomy(p):
    w = (1 + .22*p.weight + .1*p.muscle)
    f = float(p.form == 'Female')
    hip = .162*w*(1+.12*f+.14*p.hips)
    shoulder = .195*w*(1-.09*f+.13*p.shoulders)
    leg = .88+.08*p.legs
    neck = 1.49
    waist = getattr(p,'waist',0)
    chest = getattr(p,'chest',0)
    bones = {'pelvis':((0,0,leg-.08),(0,0,leg+.1),None),
             'spine':((0,0,leg+.1),(0,0,1.26),'pelvis'),
             'chest':((0,0,1.26),(0,0,neck),'spine'),
             'neck':((0,0,neck),(0,0,1.55),'chest'),
             'head':((0,0,1.55),(0,0,1.76),'neck')}
    # x, y, z, horizontal radius, depth radius, bone
    torso = [(0,0,z,a,b*w,k) for z,a,b,k in [
        (leg-.065,hip*.6,.078,'pelvis'),(leg,hip,.113,'pelvis'),
        (leg+.07,hip,.11,'pelvis'),(1.09,(.138*w-.018*f)*(1+.17*waist),.092*(1+.14*waist),'spine'),
        (1.18,.15*w*(1+.07*waist),.102*(1+.06*waist),'spine'),
        (1.29,shoulder*(.89+.055*chest),(.112+.018*f)*(1+.15*chest),'chest'),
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
        length = 1+.14*getattr(p,'foot_length',0)
        bones[c]=(bones[b][1],(x,-.13*length,.034),b)
        bones['toe'+side]=(bones[c][1],(x,-.193*length,.024),c)
        yield 'Leg'+side,[(x,y,z,r*w,r*w*d,k) for z,y,r,d,k in [
            (.06,0,.038,1,b),(.135,0,.036,1,b),(.30,.009,.059,1.1,b),
            (knee,-.012,.052,1,b),(knee+.055,-.009,.055,1,a),
            (leg-.16,0,.076,1.12,a),(leg-.04,0,.082,1.18,a),(leg+.025,0,.069,1.15,a)]],True
        yield 'Foot'+side,[(x,y,z,r*w,d,c) for z,y,r,d in [
            (.008,-.065,.052,.126),(.045,-.065,.053,.126),(.077,-.04,.048,.094),(.116,0,.038,.042)]],True
        x = s*shoulder
        u,v,h = [n+side for n in ('upper_arm','forearm','hand')]
        bones['shoulder'+side]=((s*.036,0,1.41),(x,0,1.38),'chest')
        bones[u]=((x,0,1.38),(x+s*.11,0,1.12),'shoulder'+side)
        bones[v]=(bones[u][1],(x+s*.18,-.035,.88),u)
        bones[h]=(bones[v][1],(x+s*.198,-.046,.792),v)
        for label, rows, joints in digit_profiles(p,side,x+s*.18):
            parent = h
            for n,(start,end) in enumerate(zip(joints,joints[1:]),1):
                name = digit_name(label,n,side)
                bones[name] = (rows[start][:3],rows[end][:3],parent)
                parent = name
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
    jaw = .063 + .012*p.jaw
    profile = [
        (1.478,0,.049,.049),(1.497,-.003,.046,.054),
        (1.505,-.014,.047,.068),(1.516,-.019,.052,.082),
        (1.532,-.014,jaw,.091),(1.554,-.01,.075+.006*p.jaw,.094),
        (1.582,-.008,.084,.099),(1.608,-.005,.092,.103),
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
                # Match tangents at the profile stations, including uneven spacing.
                prev = profile[max(0,i-2)]
                nxt = profile[min(len(profile)-1,i+1)]
                def curve(k):
                    v0,v1 = profile[i-1][k],profile[i][k]
                    m0 = (v1-prev[k])*(z-z0)/(z-prev[0])
                    m1 = (nxt[k]-v0)*(z-z0)/(nxt[0]-z0)
                    return v0+(v1-v0)*t*t*(3-2*t)+t*(1-t)*((1-t)*m0-t*m1)
                rows.append((0,curve(1),z0+t*(z-z0),curve(2),curve(3),'head'))
        rows.append((0,y,z,a,b,'head'))
    count = max(48,4*p.detail)
    verts,faces,groups = surface(rows,True,count)
    # Shape the clavicle, sternum and back along the existing UV rings.
    for i in range(len(torso)*count):
        x,y,z = verts[i]
        if y<0:
            clavicle = exp(-((z-1.407-.09*abs(x))/.021)**2)
            chest = exp(-((abs(x)-.077)/.058)**2-((z-1.29)/.063)**2)
            inset = exp(-(x/.023)**2-((z-1.366)/.07)**2)
            y += .004*inset-.006*clavicle-.006*chest
        else:
            y += .008*exp(-((abs(x)-.08)/.048)**2-((z-1.36)/.086)**2)
            y -= .006*exp(-(x/.022)**2-((z-1.22)/.22)**2)
        verts[i] = x,y,z
    for i in range(len(torso)*count,len(verts)):
        x,y,z = verts[i]
        if y >= 0 or z < 1.51:
            continue
        def relief(cx,cz,rx,rz):
            return exp(-((abs(x)-cx)/rx)**2-((z-cz)/rz)**2)
        depth = (.025+.006*p.nose)*relief(0,1.592,.012+.003*p.nose,.012)
        depth += (.014+.005*getattr(p,"bridge",0))*relief(0,1.61,.010,.028)
        depth += .014*relief(.012,1.585,.006,.007)
        depth += (.009+.005*getattr(p,"cheekbones",0))*relief(.049,1.599,.024,.021)
        depth += .005*relief(.037,1.642,.03,.013)
        depth -= .004*relief(.037,1.623,.026,.013)
        depth += .004*relief(0,1.554,.031,.019)
        depth += (.005+.005*getattr(p,"chin",0))*relief(0,1.523,.024,.011)
        depth -= .0018*relief(0,1.568,.004,.007)
        depth -= .0015*relief(.029,1.562,.007,.016)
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
        arc = .009*smile*u*u+.0016*u*u-.00065*cos(2*pi*u)*taper
        height = .007 if v<0 else .0045+.002*exp(-((abs(u)-.3)/.22)**2)
        return (x,-.110+6*x*x-.004*(1-v*v)*taper-.0018*sin(pi*abs(v))*taper,1.555+arc+v*height*taper)
    yield 'Upper lip','Lip',ribbon(lambda u,v:lips(u,(v+1)/2),24,3)
    yield 'Lower lip','Lip',ribbon(lambda u,v:lips(u,(v-1)/2),24,3)
    def seam(u,v):
        x,y,z = lips(u,0)
        return x,y-.0003,z+.0007*v*(1.01-u*u)
    yield 'Mouth','Dark',ribbon(seam,24,1)
    # The dental surfaces sit inside the closed mouth line and expand as the
    # jaw opens. Preserve the ribbon's UV order and leave a gap between teeth.
    for label in ('Upper teeth','Lower teeth'):
        for index in range(8):
            def tooth(u,v):
                t = (index-3.5+.486*u)*.209
                x,y,z = lips(t,0)
                return x,y+.00012,z+.00015*v
            yield label,'Enamel',ribbon(tooth,4,2)
    def tongue(u,v):
        x,y,z = lips(.69*u,0)
        return x,y+.00016,z+.00011*v
    yield 'Tongue','Tongue',ribbon(tongue,24,4)

    for s in (-1,1):
        def ear(u,v):
            t = pi*(u+1)
            radius = .52-.48*v
            rim = .006*exp(-((v+.64)/.24)**2)+.003*exp(-((v-.12)/.2)**2)
            return (s*(.089+.016*radius*cos(t)*s+.005*radius*sin(t)),
                    -.008-rim+.007*v*v,1.598+.029*radius*sin(t))
        yield oval('Ear','Skin',s*.091,.005,1.598,.013,.013,.028)
        yield 'Helix','Skin',ribbon(ear,40,12)
        yield oval('Nostril','Dark',s*.009,-.122,1.582,.003,.0018,.0013)
        center = s*(.036+.007*p.spacing)
        r = .0071*(1+.24*p.eyes)
        blink = p.expression=='Blink'
        def eye(u,v):
            x = center+.0165*u
            arc = (1.001-u*u)**.72
            z = 1.624+.0018*s*u + (0 if blink else r*arc*(v+.16*(1-v*v)))
            return x,-.1085+5*x*x-.0032*arc*(1-v*v),z
        if not blink:
            yield 'Eye','White',ribbon(eye)
            size = getattr(p,'iris_size',1.)
            pupil = getattr(p,'pupil_size',1.)
            def disc(label,mat,radius,front,dx=0,dz=0):
                def patch(u,v):
                    x = center+dx+radius*u
                    h = radius*v*(1.0001-u*u)**.5
                    return x,-.1117+5*x*x-front+16*((x-center)**2+(h+dz)**2),1.624+h+dz
                return label,mat,ribbon(patch,32,14)
            yield disc('Limbal','Dark',.0069*size,.0008)
            yield disc('Iris','Iris',.00625*size,.001)
            yield disc('Pupil','Dark',.0031*size*pupil,.0012)
            yield disc('Catchlight','White',.00125,.0015,-.002,.0024)
            yield disc('Catchlight','White',.0005,.0015,.002,-.0015)
            for sign in (-1,1):
                def fold(u,v):
                    x,y,z = eye(u,sign)
                    t = (1+v)*.5
                    arc = (1.001-u*u)**.6
                    return (x+.003*u*t,y-.0005+(.008*t**2-.0011*sin(pi*t))*arc,
                            z+sign*t*(.002+(.006 if sign>0 else .004)*arc))
                yield 'Lid','Skin',ribbon(fold,32,8)
        def lid(u,v):
            x,y,z = eye(u,1)
            return x,y-.0016,z+.00105*v*(1.01-u*u)**.4
        if blink or 'Lashes' in items:
            yield 'Lashes','Dark' if blink else 'Lashes',ribbon(lid,24,2)
        if 'Brows' in items:
            def brow(u,v):
                x = center+.025*u
                z = 1.640+.006*p.brow+.006*(1-(u-.18*s)**2)
                return x,-.114+5*x*x+.001*v*v,z+.0029*v*(1.01-u*u)**.58*(1-.42*s*u)
            yield 'Brows','Brows',ribbon(brow,24,2)


def hand(p, side, arm):
    """Join wrist and palm, then add four independently tapered fingers and a thumb."""
    sign = 1 if side == '.L' else -1
    x = arm[0][0]
    bone = 'hand'+side
    palm = [(x+sign*dx, y, z, a, b, bone) for dx,y,z,a,b in [
        (.02,-.046,.776,.012,.033),(.019,-.045,.787,.018,.043),
        (.015,-.045,.812,.023,.045),(.008,-.04,.84,.022,.036)]]
    vertices,faces,groups = surface(palm+arm,True,p.detail)
    for i,(vx,vy,vz) in enumerate(vertices):
        phase = 2*pi*(i%p.detail)/p.detail
        biceps = exp(-((vz-1.25)/.087)**2)
        elbow = exp(-((vz-1.12)/.044)**2)
        wrist = exp(-((vz-.89)/.052)**2)
        bulge = .009*(1+.5*p.muscle)*biceps*max(0,-sin(phase))**2
        ridge = .009*elbow*max(0,sin(phase))**3
        vertices[i] = vx+.003*wrist*cos(phase)**3,vy+ridge-bulge,vz
    yield 'Arm'+side,'Skin',(vertices,faces,groups)
    resolution = max(8,p.detail//2)
    for label, rows, joints in digit_profiles(p,side,x):
        bound = []
        for index, row in enumerate(rows):
            segment = next(n for n in range(1,len(joints)) if index>=joints[n])
            bound.append((*row[:5],digit_name(label,segment,side)))
        yield label+side,'Skin',surface(bound,True,resolution)


def digit_name(label, segment, side):
    return f"finger_{label.lower()}.{segment:02d}{side}"


def digit_profiles(p,side,x):
    """Use the same ring centers for the skeleton and the visible surface."""
    sign = 1 if side == '.L' else -1
    bone = 'hand'+side
    spread = getattr(p, 'finger_spread', 0)
    curl = getattr(p, 'finger_curl', 0)
    for i,(label,length,radius) in enumerate([
            ('Index',.081,.0097),('Middle',.089,.0101),
            ('Ring',.083,.0093),('Little',.067,.0081)]):
        rows = []
        for t,r in [(1,.22),(.98,.59),(.93,.8),(.78,.85),(.7,.91),
                    (.56,.87),(.43,.98),(.27,.95),(.1,1.04),(0,.92)]:
            y = -.046 + (i-1.5)*(.020+t*(.004+.004*spread))
            dx = .018+.015*t-(.008+.023*curl)*t*t
            z = .792-length*t+.011*max(0,curl)*t*t
            rows.append((x+sign*dx,y,z,r*radius,r*radius,bone))
        yield label, rows, (9,6,4,0)
    rows = [(x+sign*dx,y,z,r,r,bone) for dx,y,z,r in [
        (-.016,-.112,.758,.003),(-.016,-.111,.761,.008),
        (-.014,-.108,.771,.01),(-.012,-.101,.787,.011),
        (-.01,-.091,.802,.013),(-.005,-.077,.821,.016),(.004,-.061,.838,.011)]]
    yield 'Thumb', rows, (6,3,0)


def foot(p, side, leg, shoe=False):
    """Shape the arch and forefoot in the same coordinate frame as the shoe."""
    sign = 1 if side == '.L' else -1
    x = leg[0][0]
    width = leg[0][3]/.038
    length = 1+.14*getattr(p,'foot_length',0)
    bone = 'foot'+side
    if shoe:
        pad = p.ease
        profile = [
            (.002,-.074,.06,.143),(.014,-.074,.061,.144),
            (.018,-.074,.059,.142),(.046,-.074,.059,.141),
            (.066,-.073,.057,.133),(.081,-.052,.055,.112),
            (.108,-.017,.049,.074),(.127,0,.046,.055)]
        rows = [(x,y*length,z,a*width+pad,b*length+pad,bone) for z,y,a,b in profile]
        verts,faces,groups = surface(rows,True,max(32,p.detail))
        # A rounded rectangular toe box allows room for the big and little toes.
        for i,(vx,vy,vz) in enumerate(verts):
            if vy < -.12*length:
                widen = 1+.38*min(1,(-vy/length-.12)/.066)
                verts[i] = (x+(vx-x)*widen,vy,vz)
        yield 'Shoes','Shoes',(verts,faces[:-1],groups)
        return
    profile = [(.009,-.056,.041,.108),(.015,-.056,.049,.115),
               (.032,-.055,.051,.117),(.05,-.05,.048,.11),
               (.069,-.026,.043,.083),(.086,-.008,.04,.058),
               (.108,0,.038,.044)]
    rows = [(x,y*length,z,a*width,b*length,bone) for z,y,a,b in profile]
    count = max(20,p.detail)
    vertices, faces, groups = surface(rows+leg[1:],True,count)
    for i in range(len(profile)*count):
        vx,vy,vz = vertices[i]
        # Broaden the ball of the foot and lift the medial arch.
        forward = -vy/length
        offset = (vx-x)*(1+.32*exp(-((forward-.135)/.045)**2))
        arch = max(0,-sign*offset/.05)*exp(-((forward-.055)/.04)**2)
        vertices[i] = (x+offset,vy,vz+.016*arch*max(0,1-vz/.065))
    knee = leg[3][2]
    for i in range(len(profile)*count,len(vertices)):
        vx,vy,vz = vertices[i]
        phase = 2*pi*(i%count)/count
        patella = .009*exp(-((vz-knee)/.041)**2)*max(0,-sin(phase))**3
        calf = .009*exp(-((vz-.30)/.072)**2)*max(0,sin(phase))**2
        vertices[i] = vx,vy+calf-patella,vz
    yield 'Leg'+side,'Skin',(vertices,faces,groups)
    for i,(dx,tip,r) in enumerate([(-.034,.197,.013),(-.011,.196,.010),
                                  (.008,.189,.009),(.025,.179,.008),(.04,.165,.007)]):
        start = .125 if i<4 else .114
        rows = [(x+sign*dx*width, .024, (start+(tip-start)*t)*length,
                 r*width*f,r*f,bone) for t,f in [(0,.6),(.35,1),(.7,.94),(.9,.8),(.98,.47),(1,.18)]]
        vs,fs,gs = surface(rows,True,max(8,p.detail//2))
        # Rotate the longitudinal axis from +Z to -Y.
        yield 'Toe'+str(i+1)+side,'Skin',([(a,-c,b) for a,b,c in vs],fs,gs)


STYLES = ('Crop', 'Bob', 'Bun', 'Afro', 'Twin Puffs', 'Locs')


def puff(center, radii, count, texture, phase):
    """Irregular closed curl envelope, with deterministic multiscale relief."""
    cx,cy,cz = center
    a,b,c = radii
    rows = []
    for j in range(count//2+1):
        t = (2*j/(count//2)-1)*1.55
        rows.append((cx,cy,cz+c*sin(t),a*cos(t),b*cos(t),'head'))
    verts,faces,groups = surface(rows,True,count)
    for i,(x,y,z) in enumerate(verts):
        u,v,w = (x-cx)/a,(y-cy)/b,(z-cz)/c
        ripple = (sin(17*u+5*w+phase)*cos(15*v-7*w) +
                  .65*sin(31*w+11*v)*cos(28*u+phase) +
                  .43*cos(53*v-23*u+phase)*sin(47*w+31*u))
        factor = 1 + (.015+.052*texture)*ripple
        verts[i] = (cx+a*u*factor,cy+b*v*factor,cz+c*w*factor)
    return verts,faces,groups


def hair_detail(p, name, volume, texture):
    count = max(32,p.detail*4)
    if name=='Crop':
        # Tapered swept locks on an ellipsoidal scalp, with fine longitudinal fluting.
        for i in range(84):
            angle = 2*pi*i/84
            front = max(0,-sin(angle))
            def lock(u,v):
                t = (u+1)/2
                a = angle-(.034+.035*min(1,t*10))*v+.93*t+.19*sin(pi*t)+.012*sin(8*t+i*2.42)
                edge = 1.94+.24*sin(angle)-.30*front**4+.07*sin(i*2.31)+.075*cos(angle*4)+.065*cos(angle*7)
                part = exp(-((cos(angle)+.39)/.22)**2)*front
                polar = (edge-.105*part)*(1-t)+.06*t
                a += (.14*sin(3*angle)+.24*front)*sin(pi*t)
                flute = .0009*texture*cos(v*14+i)
                lift = (.004+.011*volume+.006*sin(i*1.75)+.019*front*(1-part))*sin(pi*t)**.62
                radius = .104+lift+(.0014+flute)*(1-v*v)-.0015*v*v-.009*max(0,1-t*10)**2
                return (radius*cos(a)*sin(polar),.004+1.11*radius*sin(a)*sin(polar),
                        1.677+1.07*radius*cos(polar)+.007*front*sin(pi*t))
            yield ribbon(lock,32,10)
            # Tapered mesh strands follow each swept guide and remain exportable.
            for j in range(5):
                phase = i*7.21+j*1.78
                def strand(u,v):
                    t = (u+1)*.5
                    lane = (j-2)*.31+.11*sin(phase+6*t)
                    width = (.018+.016*texture)*(.06+sin(pi*t)**.56)
                    x,y,z = lock(u,lane+v*width)
                    rise = .001+.003*texture*(1+sin(phase+4*t))
                    k = 1+rise*sin(pi*t)**.65/.11
                    return x*k,.004+(y-.004)*k,1.677+(z-1.677)*k
                yield ribbon(strand,22,1)
    elif name=='Afro':
        # Keep the lower front edge above the brows as volume increases.
        a = .123+.046*volume
        b = .136+.042*volume
        c = .102+.044*volume
        verts,faces,groups = puff((0,.016,1.729+.019*volume),(a,b,c),count,texture,.8)
        for i,(x,y,z) in enumerate(verts):
            if y<0 and z<1.707:
                lift = min(1,-y/.074)
                verts[i] = (x,y,z+lift*max(0,1.676-z)*.95)
        yield verts,faces,groups
    elif name=='Twin Puffs':
        r = .052+.045*volume
        for s in (-1,1):
            yield puff((s*.104,.033,1.758),(r,r*.98,r*1.08),count,texture,s)
    elif name=='Locs':
        # Sweep shorter locks from a central part down over both temples.
        for sign in (-1,1):
            for lane in range(8):
                rows = []
                for j in range(15):
                    t = 1-j/14
                    a = .1+t*1.62
                    y = -.112+.018*lane+.017*(1-t)+.053*t*t
                    radius = .108-.054*(y/.11)**2
                    x = sign*(radius*sin(a)+.008*t+.003*texture*sin(14*t+lane))
                    z = 1.684+radius*cos(a)-.02*t*t+.012*volume
                    r = (.0135+.0015*texture*sin(27*t+lane))*(.45 if j==0 else 1)
                    rows.append((x,y,z,r,r,'head'))
                yield surface(rows,True,max(8,p.detail//2))
        # Taper each lock toward its end. Leave a gap over the face.
        n = max(18,p.detail+10)
        samples = max(12,p.detail)
        for i in range(n):
            angle = -.76+(pi+1.52)*i/(n-1)
            length = .188+.098*volume+.021*sin(4.7*i)
            rows = []
            for j in range(samples+1):
                t = 1-j/samples
                z = 1.758-length*t
                spread = min(1,t*3)
                radius = .067+.041*spread+.012*t
                shift = .006*texture*sin(13*t+i*1.7)
                x = radius*cos(angle)+shift
                y = .007+1.08*radius*sin(angle)+.004*texture*cos(i+16*t)
                r = (.013-.004*t)*(1+.12*texture*cos(33*t+i))
                if j==0:
                    r *= .3
                rows.append((x,y,z,r,r,'head'))
            yield surface(rows,True,max(6,p.detail//2))


def geometry(p, items, reference=False, neutral=False):
    parts = {name:rows for name,rows,_ in anatomy(p)}
    bones = parts.pop('Bones')
    for name,rows in parts.items():
        if not reference and name=='Torso':
            yield 'Core','Skin',core(p,rows)
        elif not reference and name.startswith('Arm'):
            yield from hand(p,name[-2:],rows)
        elif not reference and name.startswith('Leg'):
            yield from foot(p,name[-2:],rows)
        elif reference:
            yield name,'Skin',surface(rows,True,p.detail)
    def shell(name,part,sl,pad,depth=0):
        rows = [(x,y,z,a+pad,b+pad+depth,k) for x,y,z,a,b,k in parts[part][sl]]
        return name,name,surface(rows,False,max(40,p.detail))
    for name in sorted(items):
        pad = p.ease
        if name in collection.STYLES:
            for mesh in collection.garments(name,parts,p,surface,items):
                yield name,name,mesh
            continue
        if name=='Skirt':
            hip = parts['Torso'][1]
            z,a,b = hip[2],hip[3]+pad+.023,hip[4]+pad+.027
            rows = [(0,0,z-d,a+flare,b+flare*.56,'pelvis') for d,flare in [
                (.39,.117),(.378,.116),(.28,.089),(.16,.05),(.06,.024),
                (0,.012),(-.055,.004),(-.059,.007),(-.09,-.002),(-.09,-.012)]]
            count = max(64,p.detail*4)
            verts,faces,groups = surface(rows,False,count)
            for i,(x,y,h) in enumerate(verts):
                wave = 1+.052*cos(16*2*pi*i/count)*max(0,(z+.05-h)/.44)
                verts[i] = (x*wave,y*wave,h)
            yield name,name,(verts,faces,groups)
        if name=='Hoodie':
            # A folded hood rests behind the neck.
            hood = [(0,y,z,a+pad,b+pad,'chest') for z,y,a,b in [
                (1.30,.156,.042,.024),(1.36,.144,.118,.052),
                (1.42,.105,.146,.086),(1.463,.062,.125,.108),
                (1.487,.047,.099,.096),(1.49,.047,.083,.079)]]
            yield name,name,surface(hood,False,max(24,p.detail))
            # A pouch follows the actual front profile of the torso.
            verts,faces,groups = [],[],{}
            for j,(row,half) in enumerate([(2,.65),(3,.82),(4,.53)]):
                _,_,z,a,b,key = parts['Torso'][row]
                for i in range(13):
                    t = (i/6-1)*half
                    k = len(verts)
                    groups.setdefault(key,[]).append(k)
                    verts.append(((a+pad+.041)*sin(t),-(b+pad+.046)*cos(t),z))
                    if j and i:
                        faces.append((k-14,k-13,k,k-1))
            yield name,name,(verts,faces,groups)
        if name in ('Shirt','Dress','Jacket','Hoodie'):
            pad += {'Shirt':.012,'Dress':.025,'Jacket':.045,'Hoodie':.037}[name]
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
            if name=='Jacket':
                zipline = [(0,-b-pad-.002,z,.006,.004,k) for x,y,z,a,b,k in rows]
                yield name,name,surface(zipline,True,8)
            if name=='Hoodie':
                for sign in (-1,1):
                    cord = [(sign*dx,-b-pad-.006,z,r,r,'chest') for dx,b,z,r in [
                        (.036,rows[6][4],1.29,.0045),(.036,rows[6][4],1.31,.0045),
                        (.036,rows[6][4],1.312,.003),(.031,rows[7][4],1.37,.003),
                        (.027,rows[8][4],1.415,.003),(.025,.054,1.456,.003)]]
                    yield name,name,surface(cord,True,10)
            for side in ('.L','.R'):
                sleeve = parts['Arm'+side][1 if name in ('Jacket','Hoodie') else 5:]
                if name in ('Hoodie','Jacket'):
                    x,y,z,a,b,k = parts['Arm'+side][0]
                    cuff = [(x,y,z+dz,a+extra+p.ease,b+extra+p.ease,k)
                            for dz,extra in [(.023,.01),(.026,.014),(.064,.014),(.07,.021)]]
                    sleeve = [(x,y,z,a-pad,b-pad,k) for x,y,z,a,b,k in cuff] + sleeve
                x,y,z,a,b,k = sleeve[-1]
                # Round the cap into the torso and tuck the inner end into the yoke.
                sign = 1 if side=='.L' else -1
                sleeve = sleeve[:-1]
                parts['Sleeve'] = sleeve + [
                    (x+sign*dx,y,z+dz,(a+pad)*r-pad,(b+pad)*r-pad,k)
                    for dx,dz,r in [(.007,-.014,1.66),(.003,-.005,1.45),
                                    (-.003,.001,1.21),(-.011,.005,.92),
                                    (-.021,.008,.58),(-.032,.009,.12)]]
                yield shell(name,'Sleeve',slice(None),pad)
        if name in ('Trousers','Shorts','Shoes','Boots'):
            for side in ('.L','.R'):
                if name in ('Trousers','Shorts'):
                    start = 4 if name=='Shorts' else 1
                    clearance = .016 if name=='Shorts' else .009
                    yield shell(name,'Leg'+side,slice(start,None),clearance+pad)
                else:
                    for _,_,mesh in foot(p,side,parts['Leg'+side],shoe=True):
                        yield name,name,mesh
                    if name=='Boots':
                        x,_,_,r,_,key = parts['Leg'+side][1]
                        shaft = [(x,.003,z,r*k+pad,r*k*1.1+pad,key) for z,k in [
                            (.083,1.37),(.118,1.48),(.155,1.51),(.225,1.92),
                            (.23,2.02),(.255,2.06),(.256,1.9)]]
                        yield name,name,surface(shaft,False,max(24,p.detail))
            if name in ('Trousers','Shorts'):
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
    if neutral:
        class Neutral:
            expression = 'Neutral'
            def __getattr__(self,key):
                return getattr(p,key)
        yield from features(Neutral(),items,oval)
    else:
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
    for name in STYLES:
        if name in items:
            item = items.get(name) if hasattr(items,'get') else None
            volume = getattr(item,'volume',.5)
            texture = getattr(item,'texture',.6)
            for detail in hair_detail(p,name,volume,texture):
                yield name,name,detail
            cap = surface([(0,.003,z,a,b,'head') for z,a,b in [
                (1.668,.099,.111),(1.705,.101,.114),(1.725,.095,.107),(1.746,.085,.096),
                (1.763,.072,.081),(1.776,.058,.065),(1.786,.039,.044),(1.792,.012,.014)]],True,2*p.detail)
            verts,faces,groups = cap
            for i in range(2*p.detail):
                x,y,z = verts[i]
                verts[i] = (x,y,z-.027*(1+sin(i*pi/p.detail))+.007*sin(i*pi*4/p.detail))
            for i,(x,y,z) in enumerate(verts):
                scale = 1 + (volume-.5)*.12*max(0,min(1,(z-1.65)/.08))
                verts[i] = (x*scale,y*scale,1.65+(z-1.65)*scale)
            if name=='Crop':
                for j,(x,y,z) in enumerate(verts):
                    verts[j] = (.99*x,.99*y,1.675+.95*(z-1.675)+.036*max(0,1-(z-1.668)/.03)*max(0,-y/.11)**3)
            yield name,name,cap
            yield oval(name,name,0,.063,1.65,.087,.055,.13 if name=='Bob' else .09)
            if name=='Bun':
                r = .044+.04*volume
                yield oval(name,name,0,.107,1.741,r,r+.004,r)
    if 'Hat' in items:
        yield oval('Hat','Hat',0,.004,1.743,.116,.126,.079)
        yield oval('Hat','Hat',0,0,1.706,.165,.172,.009)
