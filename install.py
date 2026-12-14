import bpy, os
assert bpy.ops.preferences.addon_install(filepath=os.path.abspath('FIGDEN-0.1.0.zip'))=={'FINISHED'}
assert bpy.ops.preferences.addon_enable(module='figden')=={'FINISHED'}
assert bpy.ops.figden.action(action='Create')=={'FINISHED'}
print('INSTALL PASS')
