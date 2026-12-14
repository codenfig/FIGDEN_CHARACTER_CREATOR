"""Stable per-material UV islands for FIGDEN profiles, patches and end caps."""
from math import cos, sin, pi


def circle(count):
    return [(.5+.5*cos(2*pi*i/count),.5+.5*sin(2*pi*i/count)) for i in range(count)]


def charts(label, vertices, faces):
    """Keep loop order from model.surface or model.ribbon, including the wrap quad."""
    first = faces[0]
    stride = max(first)-1
    rings = len(vertices)//stride
    count = (rings-1)*stride
    if first == (0,1,stride+1,stride) and len(faces)>=count:
        seam = round(stride/4)
        coords = []
        for j in range(rings-1):
            def height(k):
                if label=='Core':
                    # Give the dense neck and face rows the top 46% of the island.
                    return .54*min(k,9)/9 + .46*max(0,k-9)/(rings-10)
                return k/(rings-1)
            low,high = height(j), height(j+1)
            for i in range(stride):
                col = (i-seam)%stride
                u,v = col/stride,(col+1)/stride
                coords.extend(((u,low),(v,low),(v,high),(u,high)))
        weight = 60 if label=='Core' else 14 if label.startswith(('Arm.','Leg.')) else 1
        yield weight,coords
        for cap in faces[count:]:
            yield .06,circle(len(cap))
    elif first == (0,stride,stride+1,1):
        # Ribbons have no horizontal wrap.
        yield 1,[(i//stride/(rings-1),i%stride/(stride-1)) for f in faces for i in f]
    elif first == (0,1,stride+1,stride) and len(faces)==(rings-1)*(stride-1):
        yield 1,[(i%stride/(stride-1),i//stride/(rings-1)) for f in faces for i in f]
    else:
        raise ValueError('Unsupported surface layout: '+label)


def pack(islands):
    """Partition unit space by fixed weights, preserving positions across morphs."""
    result = [None]*len(islands)
    def split(indices,x,y,w,h):
        if len(indices)==1:
            i = indices[0]
            pad = min(.003,w*.08,h*.08)
            result[i] = [(x+pad+u*(w-2*pad),y+pad+v*(h-2*pad)) for u,v in islands[i][1]]
            return
        total = sum(islands[i][0] for i in indices)
        acc = 0
        for k,i in enumerate(indices[:-1],1):
            acc += islands[i][0]
            if acc>=total/2:
                break
        fraction = acc/total
        if w>=h:
            split(indices[:k],x,y,w*fraction,h)
            split(indices[k:],x+w*fraction,y,w*(1-fraction),h)
        else:
            split(indices[:k],x,y,w,h*fraction)
            split(indices[k:],x,y+h*fraction,w,h*(1-fraction))
    split(sorted(range(len(islands)), key=lambda i:-islands[i][0]),0,0,1,1)
    return [point for chart in result for point in chart]


def apply(mesh, coords):
    if len(coords)!=len(mesh.loops):
        raise ValueError('UV corner count mismatch')
    layer = mesh.uv_layers.new(name='FIGDEN_UV',do_init=False)
    layer.data.foreach_set('uv',[value for pair in coords for value in pair])


def layout(mesh,path):
    """Write an editable, transparent SVG guide with shared edges drawn once."""
    if not mesh.uv_layers.active:
        raise ValueError('Update the selected character to generate UVs first')
    uv = mesh.uv_layers.active.data
    edges = set()
    for polygon in mesh.polygons:
        pts = [(round(2048*uv[i].uv.x,3),round(2048*(1-uv[i].uv.y),3)) for i in polygon.loop_indices]
        for a,b in zip(pts,pts[1:]+pts[:1]):
            edges.add((min(a,b),max(a,b)))
    with path.open('w',encoding='utf8') as output:
        output.write('<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048">\n')
        output.write('<path fill="none" stroke="#344960" stroke-width="0.6" d="')
        for (x,y),(a,b) in sorted(edges):
            output.write(f'M{x} {y}L{a} {b}')
        output.write('"/></svg>\n')


def skin_image(mesh, settings, bounds=None):
    """Create a packed, paintable sRGB base color with repeatable pigment variation."""
    import bpy
    import numpy as np

    layer = mesh.uv_layers.get('FIGDEN_UV')
    if not layer:
        raise ValueError('Update the original character first to create its UV map')
    if bounds is None:
        # Preserve the original API for previously generated meshes.
        coords = np.empty(len(layer.data)*2,dtype=np.float32)
        layer.data.foreach_get('uv',coords)
        coords = coords.reshape(-1,2)
        lower,upper = coords.min(axis=0),coords.max(axis=0)
    else:
        lower,upper = bounds[:2],bounds[2:]
    size = int(getattr(settings,'skin_size','1024'))
    rng = np.random.default_rng(408)
    axis = (np.arange(size,dtype=np.float32)+.5)/size
    u = (axis[None,:]-lower[0])/(upper[0]-lower[0])
    v = (axis[:,None]-lower[1])/(upper[1]-lower[1])
    grain = rng.standard_normal((size,size),dtype=np.float32)*.055
    # Blend noise fields sampled at multiple physical scales.
    for count, amplitude in ((12,.09),(46,.062),(190,.043)):
        grid = rng.standard_normal((count,count),dtype=np.float32)
        pos = axis*(count-1)
        lo = pos.astype(np.int32)
        t = pos-lo
        t = (t*t*(3-2*t)).astype(np.float32)
        stripe = grid[:,lo]*(1-t)+grid[:,lo+1]*t
        grain += amplitude*(stripe[lo]*(1-t[:,None])+stripe[lo+1]*t[:,None])
    for frequency, amplitude in ((94,.012),):
        phase = rng.uniform(0,2*pi)
        grain += amplitude*np.sin(axis[:,None]*frequency*2*pi+phase)*np.cos(axis[None,:]*frequency*2*pi-phase)
    # Slightly warmer cheeks and a soft band of fine freckles across the nose.
    cheeks = np.exp(-((abs(u-.5)-.09)/.046)**2 - ((v-.73)/.043)**2)
    band = np.exp(-((u-.5)/.13)**4-((v-.735)/.025)**2)
    flecks = (rng.random((size,size),dtype=np.float32) < .042*band).astype(np.float32)
    for dim in (0,1):
        flecks += .41*(np.roll(flecks,1,dim)+np.roll(flecks,-1,dim))
    eyes = np.exp(-((abs(u-.5)-.064)/.037)**2-((v-.777)/.018)**2)
    grain -= .23*eyes
    strength = settings.variation
    pixels = np.ones((size,size,4),dtype=np.float32)
    for channel, warmth in enumerate((.22,-.17,-.22)):
        linear = settings.skin[channel]*(1+strength*(grain+warmth*cheeks-.58*flecks))
        linear = np.clip(linear,0,1)
        pixels[:,:,channel] = np.where(linear<=.0031308,12.92*linear,1.055*linear**(1/2.4)-.055)
    image = bpy.data.images.new('FIGDEN Skin',width=size,height=size,alpha=False)
    try:
        image.pixels.foreach_set(pixels.ravel())
        image.update()
        image.pack()
    except Exception:
        bpy.data.images.remove(image)
        raise
    return image
