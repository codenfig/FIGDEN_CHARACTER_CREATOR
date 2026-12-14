"""Create an independent rest-pose skin for sculpting without altering the avatar."""
import bpy
import bmesh
from mathutils import Vector
from .build import select


def validate(mesh):
    """Reject broken joints, floating geometry and open surfaces."""
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        if not bm.faces or any(not e.is_manifold for e in bm.edges):
            raise ValueError('Open surface. Try a different sculpt resolution.')
        remaining = set(bm.verts)
        stack = [remaining.pop()]
        while stack:
            v = stack.pop()
            for edge in v.link_edges:
                other = edge.other_vert(v)
                if other in remaining:
                    remaining.remove(other)
                    stack.append(other)
        if remaining:
            raise ValueError('Disconnected skin. Adjust proportions or sculpt resolution.')
    finally:
        bm.free()


def create(context, rig, resolution):
    source = next((o for o in rig.children if o.get('figden_part')=='Skin'),None)
    if not source:
        raise ValueError('Select a generated FIGDEN body')
    mesh = source.data.copy()
    obj = bpy.data.objects.new('FIGDEN Sculpt',mesh)
    active = context.object
    selected = list(context.selected_objects)
    try:
        context.collection.objects.link(obj)
        obj.matrix_world = source.matrix_world.copy()
        obj.location += Vector((1.5,0,0))
        if mesh.shape_keys:
            obj.shape_key_clear()
        obj.vertex_groups.clear()
        mesh.materials.clear()
        for uv in list(mesh.uv_layers):
            mesh.uv_layers.remove(uv)
        select(context,obj)
        mesh.remesh_voxel_size = (max(v.co.z for v in mesh.vertices)-min(v.co.z for v in mesh.vertices))/resolution
        mesh.remesh_voxel_adaptivity = 0
        if bpy.ops.object.voxel_remesh() != {'FINISHED'}:
            raise ValueError('Voxel remesh failed')
        mesh = obj.data
        validate(mesh)
        mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
        obj['figden_sculpt'] = True
        obj['figden_source_name'] = rig.name
        return obj
    except Exception:
        mesh = obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
        if not mesh.users:
            bpy.data.meshes.remove(mesh)
        for other in selected:
            other.select_set(True)
        context.view_layer.objects.active = active
        raise
