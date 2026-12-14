"""Build independent sculpt meshes and verify the originals survive intact."""
import os
import sys
import bpy

sys.path.insert(0,os.getcwd())
import figden

figden.register()
settings = bpy.context.scene.figden
for form in ('Female','Male'):
    settings.form = form
    assert bpy.ops.figden.action(action='Create') == {'FINISHED'}
    rig = bpy.context.object
    skin = next(o for o in rig.children if o.get('figden_part')=='Skin')
    data = skin.data
    counts = (len(data.vertices),len(data.polygons),len(skin.vertex_groups))
    previous = 0
    for resolution in (200,350,550):
        figden.select(bpy.context,rig)
        settings.sculpt_resolution = resolution
        assert bpy.ops.figden.action(action='Sculpt') == {'FINISHED'}
        copy = bpy.context.object
        assert copy.get('figden_sculpt') and not copy.parent and not copy.modifiers
        assert copy.data != data and not copy.data.uv_layers and not copy.vertex_groups
        assert not copy.data.validate() and len(copy.data.vertices)>previous
        previous = len(copy.data.vertices)
        assert skin.data == data and skin.modifiers[0].object==rig and data.uv_layers.active
        assert counts == (len(data.vertices),len(data.polygons),len(skin.vertex_groups))
        print(form,resolution,previous)
        figden.select(bpy.context,rig)
figden.unregister()
print('SCULPT PASS')
