"""Test the actual dense body, skinning, pose and exported glTF geometry."""
import os, sys, bpy, json, tempfile
from pathlib import Path
sys.path.insert(0,os.getcwd())
import figden
figden.register()
p = bpy.context.scene.figden

def act(a,path=''):
    assert bpy.ops.figden.action(action=a,filepath=str(path))=={'FINISHED'}

assert p.density=='High'
render=bpy.context.scene.render
render.use_simplify=True
render.simplify_subdivision=0
counts = []
for level in ['Standard','Medium','High']:
    p.density = level
    act('Update' if counts else 'Create')
    rig = bpy.context.object
    skin = next(o for o in rig.children if o.get('figden_part')=='Skin')
    mesh = skin.data
    assert render.use_simplify and render.simplify_subdivision==0
    print(level,len(mesh.vertices),len(mesh.polygons),len(skin.vertex_groups))
    assert mesh.uv_layers.active and not mesh.validate()
    assert all(abs(sum(g.weight for g in v.groups)-1)<.0001 for v in mesh.vertices)
    assert all(skin.vertex_groups[g.group].name in rig.data.bones for v in mesh.vertices for g in v.groups)
    counts.append(len(mesh.polygons))
assert counts[2]>counts[0]*15 and counts[1]>counts[0]*3
assert len(figden.garment.anchors(p))==1728
with tempfile.TemporaryDirectory() as folder:
    path=Path(folder)/'dense.gltf'
    p.format='glTF'
    act('Export',path)
    data=json.loads(path.read_text())
    primitive=next(m for m in data['meshes'] if m['name'].startswith('Skin'))['primitives'][0]
    assert 'WEIGHTS_0' in primitive['attributes']
    assert data['accessors'][primitive['indices']]['count']>=3*counts[2]
    legacy=json.loads(figden.dump(p))
    del legacy['density']
    figden.restore(p,legacy)
    assert p.density=='Standard'
print('DENSITY PASS')
