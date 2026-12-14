"""Check Blender undo snapshots in background mode."""
import os, sys, json, bpy
sys.path.insert(0,os.getcwd())
import figden
figden.register()
bpy.ops.figden.action(action='Create')
old = bpy.context.object['preset']
bpy.ops.ed.undo_push(message="Before")
bpy.ops.figden.preview(height=2.1,expression='Smile')
assert bpy.context.object['preset']!=old
bpy.ops.ed.undo_push(message="After")
assert bpy.ops.ed.undo()=={'FINISHED'}
assert bpy.context.object['preset']==old
print('UNDO PASS')
figden.unregister()
