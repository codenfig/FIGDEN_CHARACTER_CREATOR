"""Check portrait controls, 2K texture placement and independent facial animation."""
import bpy
import json
import os
import sys
import numpy as np

sys.path.insert(0,os.getcwd())
import figden
figden.register()
p = bpy.context.scene.figden


def act(action):
    assert bpy.ops.figden.action(action=action)=={'FINISHED'}


def body(rig):
    return next(o for o in rig.children if (o.get('figden_part') or
                o.get('figden_animation_part'))=='Skin')


def points(obj):
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    arr = np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get('co',arr.ravel())
    return arr


act('Create')
rig = bpy.context.object
base = points(body(rig))
legacy = json.loads(figden.dump(p))
for key in figden.PORTRAIT:
    legacy.pop(key)
    setattr(p,key,.8)
act('Update')
skin = body(rig)
diff = np.linalg.norm(points(skin)-base,axis=1)
assert diff.max()>.002 and not np.any(diff[base[:,2]<1.40])
figden.restore(p,legacy)
assert all(getattr(p,k)==0 for k in figden.PORTRAIT)
act('Read character')
bounds = skin['figden_core_uv']
assert bounds[2]<.9 or bounds[3]<.9
p.skin_size='2048'
act('Make skin')
img = bpy.data.images[p.skin_image]
assert img.packed_file and tuple(img.size)==(2048,2048)
act('Update')
skin = body(rig)
assert any(getattr(n,'image',None)==img for n in skin.active_material.node_tree.nodes)
bpy.ops.preferences.addon_enable(module='rigify')
act('Animate')
copy = bpy.context.object
assert body(copy).data.shape_keys!=skin.data.shape_keys
for arm in (rig,copy):
    figden.select(bpy.context,arm)
    p.face_pose='Neutral'
    act('Face pose')
    original = points(body(arm))
    for channel in ('cheek_puff','grin','scowl','open_mouth','lift_brows'):
        p.face_pose='Custom'
        setattr(p,channel,1.)
        act('Face pose')
        d = np.linalg.norm(points(body(arm))-original,axis=1)
        assert d.max()>.002 and not np.any(d[original[:,2]<1.40]),channel
        setattr(p,channel,0.)
    p.face_pose='Neutral'
    act('Face pose')
    assert np.max(abs(points(body(arm))-original))<1e-5
print('PORTRAIT PASS')
