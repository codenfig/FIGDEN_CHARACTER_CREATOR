import bpy, os
assert bpy.ops.preferences.addon_install(filepath=os.path.abspath('figden_character_studio_v0.13.0.zip'))=={'FINISHED'}
assert bpy.ops.preferences.addon_enable(module='figden')=={'FINISHED'}
import figden
assert figden.bl_info['name'] == 'FIGDEN Character Studio'
assert figden.FIGDEN_PT_panel.bl_label == figden.bl_info['name']
assert bpy.ops.figden.action(action='Create')=={'FINISHED'}
assert bpy.ops.figden.action(action='Scan')=={'FINISHED'}
assert len(bpy.context.scene.figden.entries)==4
print('INSTALL PASS')
