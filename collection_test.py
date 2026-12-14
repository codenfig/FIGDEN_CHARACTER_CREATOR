"""Exercise the eight new garments on the native high-poly rig."""
import bpy, os, sys, tempfile
from pathlib import Path
sys.path.insert(0,os.getcwd())
import figden
figden.register()
p = bpy.context.scene.figden

def act(a,path=''):
    assert bpy.ops.figden.action(action=a,filepath=str(path))=={'FINISHED'}

act('Create')
assert set().union(*figden.collection.FILTERS.values())=={n for n,k in figden.ASSETS.items() if k=='Clothing' and n not in figden.SLOTS}
for group,names in figden.collection.FILTERS.items():
    assert {n for n,k in figden.ASSETS.items() if figden.collection.visible(n,group,k)}==names
p.items.remove(p.items.find('Scarf'))
act('Refresh wardrobe')
assert p.items['Shirt'].worn and 'Scarf' in p.items
rig = bpy.context.object
with tempfile.TemporaryDirectory() as folder:
    for name,(fabric,color) in figden.collection.STYLES.items():
        assert name in figden.icons
        p.selected = name
        item = p.items[name]
        assert item.fabric==fabric
        path = Path(folder)/(name+'.json')
        act('Save asset',path)
        item.fabric = 'Leather'
        act('Import asset',path)
        assert item.fabric==fabric and item.worn
for i,style in enumerate(figden.collection.LOOKS):
    p.form = 'Male' if i%2 else 'Female'
    p.weight = .32 if i%2 else -.18
    p.outfit = style
    act('Outfit')
    act('Update')
    parts = {o['figden_part']:o for o in rig.children}
    assert len(parts['Skin'].data.polygons)>100000
    for name in figden.collection.LOOKS[style]:
        obj = parts[name]
        assert obj.modifiers['Skeleton'].object==rig
        assert obj.data.uv_layers.active and not obj.data.validate()
        assert all(abs(sum(g.weight for g in v.groups)-1)<1e-4 for v in obj.data.vertices)
    act('Check fit')
    print(style,p.fit_report)
print('COLLECTION PASS')
