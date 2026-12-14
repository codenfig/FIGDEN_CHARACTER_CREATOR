import bpy, os
assert bpy.ops.preferences.addon_install(filepath=os.path.abspath('figden_character_studio_v0.19.0.zip'))=={'FINISHED'}
assert bpy.ops.preferences.addon_enable(module='figden')=={'FINISHED'}
import figden
assert figden.bl_info['name'] == 'FIGDEN Character Studio'
assert figden.FIGDEN_PT_panel.bl_label == figden.bl_info['name']
assert bpy.ops.figden.action(action='Create')=={'FINISHED'}
assert set(figden.collection.STYLES).issubset(figden.icons.keys())
skin=next(o for o in bpy.context.object.children if o.get('figden_part')=='Skin')
assert len(skin.data.polygons)>150000
assert "CheekPuff" in skin.data.shape_keys.key_blocks
assert bpy.ops.figden.action(action='Scan')=={'FINISHED'}
assert len(bpy.context.scene.figden.entries)==4
assert bpy.ops.figden.action(action='Enter pose')=={'FINISHED'}
assert 'target_foot.L' in bpy.context.object.pose.bones
assert 'knee_pole.L' in bpy.context.object.pose.bones
assert bpy.ops.figden.action(action='Exit pose')=={'FINISHED'}
print('INSTALL PASS')
