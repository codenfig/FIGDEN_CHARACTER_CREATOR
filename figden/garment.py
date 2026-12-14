"""Portable garment binding to a fixed resolution procedural body."""
from math import isfinite
from mathutils import Vector
from mathutils.kdtree import KDTree
from .model import geometry


class Reference:
    detail = 16

    def __init__(self, settings):
        self.settings = settings

    def __getattr__(self, key):
        return getattr(self.settings,key)


def anchors(p):
    points = []
    for name,mat,(vertices,faces,groups) in geometry(Reference(p),set(),reference=True):
        if mat != 'Skin':
            continue
        bones = [None]*len(vertices)
        for key,ids in groups.items():
            for i in ids:
                bones[i] = key
        points.extend(zip(vertices,bones))
    return points


def bind(context,rig,source,p):
    points = anchors(p)
    tree = KDTree(len(points))
    for i,(v,bone) in enumerate(points):
        tree.insert(v,i)
    tree.balance()
    matrix = rig.matrix_world.inverted() @ source.matrix_world
    bindings = []
    for vertex in source.data.vertices:
        v = (matrix @ vertex.co)*(1.775/p.height)
        near = tree.find_n(v,4)
        total = sum(1/max(distance,.0001)**2 for _,_,distance in near)
        weights = [(i,1/max(distance,.0001)**2/total) for _,i,distance in near]
        offset = v-sum((Vector(points[i][0])*w for i,w in weights),Vector())
        bindings.append([weights,list(offset)])
    layer = source.data.uv_layers.active
    coords = [list(loop.uv) for loop in layer.data] if layer else []
    return dict(bindings=bindings,uv=coords,faces=[list(f.vertices) for f in source.data.polygons])


def fit(p,data):
    points = anchors(p)
    vertices,groups = [],{}
    for weights,offset in data['bindings']:
        v = Vector(offset)
        if len(v)!=3 or len(weights)!=4:
            raise ValueError('Bad garment binding')
        for i,w in weights:
            v += Vector(points[i][0])*w
        bone = points[weights[0][0]][1]
        groups.setdefault(bone,[]).append(len(vertices))
        vertices.append(v)
    faces = data['faces']
    if not faces or any(len(set(face))!=len(face) or len(face)<3 or
        any(type(i)!=int or not 0<=i<len(vertices) for i in face) for face in faces):
        raise ValueError('Invalid garment faces')
    coords = data.get('uv')
    if coords and (len(coords)!=sum(map(len,faces)) or
                   any(len(pair)!=2 or not all(isfinite(x) for x in pair) for pair in coords)):
        raise ValueError('Invalid garment UV coordinates')
    return vertices,faces,groups
