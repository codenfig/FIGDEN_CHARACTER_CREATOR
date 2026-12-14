"""Measure surface intersections in the current evaluated pose."""
import json

import bpy
from mathutils.bvhtree import BVHTree

from .model import ASSETS


def surface(obj, graph):
    evaluated = obj.evaluated_get(graph)
    mesh = evaluated.to_mesh()
    try:
        matrix = evaluated.matrix_world
        return BVHTree.FromPolygons([matrix @ v.co for v in mesh.vertices],
                                    [tuple(f.vertices) for f in mesh.polygons])
    finally:
        evaluated.to_mesh_clear()


def obstacles(rig, graph, exclude=None):
    parts = {o.get('figden_part'):o for o in rig.children}
    if 'Skin' not in parts:
        raise ValueError('Missing generated skin')
    return {name:surface(obj,graph) for name,obj in parts.items()
            if name != exclude and (name=='Skin' or ASSETS.get(name)=='Clothing')}


def check(context, rig):
    trees = obstacles(rig, context.evaluated_depsgraph_get())
    names = sorted(trees)
    if len(names)==1:
        raise ValueError('Generate an outfit first')
    lines = []
    for i,name in enumerate(names):
        for other in names[:i]:
            count = len(trees[name].overlap(trees[other]))
            if count:
                lines.append(f'{name} / {other}  {count}')
    return lines or ['No surface crossings detected']


def suggest(context, rig, p, settings):
    name = p.selected
    obj = next((o for o in rig.children if o.get('figden_part')==name),None)
    if not obj or ASSETS.get(name)!='Clothing':
        raise ValueError('Choose a generated garment in Edit')
    preset = json.loads(rig['preset'])
    if json.loads(settings) != preset:
        raise ValueError('Update selected or read selected settings first')
    graph = context.evaluated_depsgraph_get()
    targets = obstacles(rig,graph,name)

    def score(candidate):
        tree = surface(candidate,graph)
        return sum(len(tree.overlap(other)) for other in targets.values())

    initial = best = score(obj)
    start = chosen = p.items[name].clearance
    if initial and start < .034999:
        trial = obj.copy()
        mesh = obj.data.copy()
        try:
            trial.data = mesh
            context.collection.objects.link(trial)
            base = [(v.co.copy(),v.normal.copy()) for v in mesh.vertices]
            for mm in (1,2,4,6,9,13,18,25,35):
                gap = min(.035,start+mm*.001)
                distance = (gap-start)*p.height/1.775
                for v,(co,normal) in zip(mesh.vertices,base):
                    v.co = co + normal*distance
                mesh.update()
                graph.update()
                count = score(trial)
                if count < best:
                    best,chosen = count,gap
                if not best or gap >= .035:
                    break
        finally:
            bpy.data.objects.remove(trial,do_unlink=True)
            bpy.data.meshes.remove(mesh)
    if chosen > start:
        p.items[name].clearance = chosen
        return [f'{name} pairs   {initial} → {best} (trial)', 'Update selected, then check again']
    return [f'{name} pairs   {initial}', 'No better gap found' if initial else 'No adjustment needed']
