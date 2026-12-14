import json, os, shutil, sys, tempfile
from pathlib import Path
import bpy
sys.path.insert(0,os.getcwd())
import figden
figden.register()
p = bpy.context.scene.figden

def act(action,path=''):
    assert bpy.ops.figden.action(action=action,filepath=str(path))=={'FINISHED'}

act('Scan')
act('Scan')
assert len(p.entries)==4
for i,row in enumerate(p.entries):
    assert row.icon_key in figden.icons
    act('Browse',row.path)
    act('Update' if i else 'Create')
act('Reset')
act('Update')
rig = bpy.context.object
p.source = next(o for o in rig.children if o['figden_part']=='Shirt')
for i,slot in enumerate(figden.SLOTS):
    p.slot = slot
    act('Bind')
    p.items[slot].clearance = .003*i
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    folder = root/'Layers'
    folder.mkdir()
    act('Save asset',folder/'Top.json')
    shutil.copy('figden/starter/Amani.png',folder/'Top.png')
    (root/'bad.json').write_text('{')
    act('Save',root/'Outfit.json')
    act('Reset')
    act('Load',root/'Outfit.json')
    act('Update')
    parts = {o['figden_part']:o for o in rig.children}
    for slot in figden.SLOTS:
        ob = parts[slot]
        assert ob.data.uv_layers.active and any(m.type=='ARMATURE' and m.object==rig for m in ob.modifiers)
    assert (parts['Custom'].data.vertices[0].co-parts['Custom 4'].data.vertices[0].co).length>.008
    p.folder = tmp
    act('Scan')
    assert len(p.entries)==2
    p.search = 'layers'
    row, = figden.catalog.matches(p)
    assert row.icon_key in figden.icons
    p.slot = 'Custom 3'
    act('Browse',row.path)
    assert abs(p.items[p.slot].clearance-.009)<1e-6
    assert abs(p.items['Custom 2'].clearance-.003)<1e-6
    data = json.loads(figden.dump(p))
    data['items'] = [r for r in data['items'] if r['name'] not in figden.SLOTS[1:]]
    for r in data['items']:
        r.pop('binding',None)
        r.pop('clearance',None)
    figden.restore(p,data)
    assert p.custom and all(not p.items[s].binding for s in figden.SLOTS[1:])
    act('Update')
    assert {o['figden_part'] for o in rig.children}.intersection(figden.SLOTS)=={'Custom'}
figden.unregister()
print('CATALOG PASS')
