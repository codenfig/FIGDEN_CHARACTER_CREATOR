import os,sys
sys.path.insert(0,os.getcwd())
from figden.model import geometry,ASSETS
from figden.uv import charts,pack
import figden,bpy
figden.register()
p=bpy.context.scene.figden
for detail in (8,15,32):
    p.detail=detail
    for name,key,(vs,fs,gs) in geometry(p,set(ASSETS)):
        coords=pack(list(charts(name,vs,fs)))
        assert len(coords)==sum(map(len,fs))
        assert all(0<=a<=1 and 0<=b<=1 for a,b in coords)
    print('UV PASS',detail)
figden.unregister()
