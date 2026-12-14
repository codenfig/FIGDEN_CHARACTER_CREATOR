"""Bake the body before armature deformation so exports use the same surface."""
import bpy


def refine(context, obj, level):
    if not level:
        return
    base = obj.data
    if base.shape_keys:
        raise ValueError('Body subdivision requires a skin mesh without shape keys')
    render = context.scene.render
    simplify = render.use_simplify
    modifier = obj.modifiers.new('Body surface','SUBSURF')
    try:
        if simplify:
            render.use_simplify = False
        modifier.levels = level
        modifier.render_levels = level
        modifier.uv_smooth = 'NONE'
        graph = context.evaluated_depsgraph_get()
        refined = bpy.data.meshes.new_from_object(
            obj.evaluated_get(graph), preserve_all_data_layers=True, depsgraph=graph)
    finally:
        obj.modifiers.remove(modifier)
        if simplify:
            render.use_simplify = True
    if len(refined.polygons)<=len(base.polygons) or not refined.uv_layers.active:
        bpy.data.meshes.remove(refined)
        raise ValueError('Could not generate the dense skin surface')
    obj.data = refined
    if not base.users:
        bpy.data.meshes.remove(base)
