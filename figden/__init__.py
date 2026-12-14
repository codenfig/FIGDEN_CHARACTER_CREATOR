# SPDX-License-Identifier: GPL-3.0-or-later
bl_info = {
    "name": "FIGDEN Character Studio", "author": "FIGDEN contributors",
    "version": (0, 19, 0), "blender": (4, 2, 0),
    "location": "View3D > Sidebar > FIGDEN", "category": "Add Mesh"
}
import bpy
import bpy.utils.previews
import json
import base64
import zlib
from . import garment, thumbs, uv, face, sculpt, catalog, fitcheck, controls, foot, collection
import random
from pathlib import Path
from bpy.props import (StringProperty, BoolProperty, FloatProperty, FloatVectorProperty,
                       EnumProperty, CollectionProperty, PointerProperty, IntProperty)
from .preview import Preview
from .model import SLOTS, STYLES, OUTFITS, ASSETS, DEFAULT
from .build import build, current, pose, metarig, select, rigify_copy, pose_hand

TABS = ['Character','Body','Face','Skin','Clothing','Hair','Rigging','Export','Library']
LIMBS = ['finger_spread','finger_curl','foot_length']
BODY = ['weight','muscle','shoulders','chest','waist','hips','legs'] + LIMBS
PORTRAIT = ['bridge','cheekbones','chin']
FACE = ['eyes','spacing','nose','jaw','mouth','brow']+PORTRAIT
FIELDS = ['density','iris_size','pupil_size','skin_image','skin_roughness','iris','variation','form','age','height','detail','skin','ease','expression']+BODY+FACE
icons = None


def choices(names):
    return EnumProperty(items=[(s,s,'') for s in names])


def color(rgb):
    return FloatVectorProperty(subtype='COLOR',min=0,max=1,default=rgb)


class FigItem(bpy.types.PropertyGroup):
    worn: BoolProperty()
    binding: StringProperty()
    clearance: FloatProperty(name='Layer clearance',min=0,max=.035,unit='LENGTH')
    volume: FloatProperty(name='Volume',min=0,max=1,default=.5)
    texture: FloatProperty(name='Texture',min=0,max=1,default=.6)
    fabric: choices(['Default','Cotton','Denim','Satin','Leather'])
    color: color((.1,.24,.35))
    offset: FloatVectorProperty(subtype='TRANSLATION',unit='LENGTH',min=-1,max=1)
    size: FloatProperty(default=1,min=.5,max=2)


class FigSettings(bpy.types.PropertyGroup):
    tab: choices(TABS)
    foot_side: choices(['Left','Right'])
    foot_move: choices(foot.MOVES)
    foot_angle: FloatProperty(name='Step angle',subtype='ANGLE',default=.174532925,min=-.785398,max=.785398)
    form: choices(['Female','Male'])
    height: FloatProperty(min=1.35,max=2.25,default=1.75,unit='LENGTH')
    age: IntProperty(min=18,max=85,default=30)
    sculpt_resolution: IntProperty(name='Voxels along height',min=200,max=550,default=350)
    density: choices(['High','Standard','Medium'])
    detail: IntProperty(name='Ring segments',min=8,max=32,default=16)
    iris_size: FloatProperty(name='Iris size',min=.7,max=1.07,default=1)
    pupil_size: FloatProperty(name='Pupil size',min=.45,max=1.5,default=1)
    iris: FloatVectorProperty(name='Iris color', subtype='COLOR', min=0, max=1, default=(.12,.048,.018))
    variation: FloatProperty(name='Skin variation', min=0, max=1, default=.32)
    skin_size: choices(['1024','2048'])
    skin_image: StringProperty(name='Base color image')
    skin_roughness: FloatProperty(name='Roughness',min=0,max=1,default=.55)
    skin: color((.39,.165,.085))
    expression: choices(['Neutral','Smile','Frown','Blink'])
    ease: FloatProperty(name='Garment clearance',min=0,max=.03,unit='LENGTH')
    items: CollectionProperty(type=FigItem)
    outfit: choices(list(OUTFITS))
    query: StringProperty(name='Search')
    category: choices(['All','Clothing','Accessories']+list(collection.FILTERS))
    fit_report: StringProperty(options={"SKIP_SAVE"})
    selected: choices(['Shirt']+[s for s in ASSETS if s!='Shirt'])
    custom: StringProperty()
    slot: choices(SLOTS)
    folder: StringProperty(name='Library folder',subtype='DIR_PATH')
    indexed_folder: StringProperty(options={'SKIP_SAVE'})
    entries: CollectionProperty(type=catalog.CatalogEntry,options={'SKIP_SAVE'})
    filter_kind: choices(['All','Characters','Clothing','Accessories','Hair'])
    search: StringProperty(name='Name or category',update=lambda self,context: setattr(self,'page',1))
    page: IntProperty(default=1,min=1)
    source: PointerProperty(type=bpy.types.Object,name='Garment mesh')
    hand_side: choices(['Both','Left','Right'])
    face_pose: choices(list(face.PRESETS)+['Custom'])
    gesture: choices(['Rest','Relaxed','Grip','Point','Victory','Custom'])
    stance: choices(['Rest','Wave','T Pose'])
    format: choices(['GLB','glTF','FBX','OBJ'])


for channel in face.CHANNELS:
    FigSettings.__annotations__[channel] = FloatProperty(
        name=channel.replace('_',' ').title(),min=-1 if channel.startswith('look_') else 0,max=1)


DIGITS = ('thumb','index','middle','ring','little')
for digit in DIGITS:
    FigSettings.__annotations__['bend_'+digit] = FloatProperty(name=digit.title(),min=0,max=1)


for key in BODY+FACE:
    FigSettings.__annotations__[key] = FloatProperty(name=key.replace('_',' ').title(),min=-1,max=1)


def init(p):
    for key,category in ASSETS.items():
        if key in p.items:
            continue
        item = p.items.add()
        item.name = key
        item.worn = key in DEFAULT
        if key in collection.STYLES:
            item.fabric,item.color = collection.STYLES[key]
            continue
        item.fabric = {'Hoodie':'Cotton','Shorts':'Denim','Skirt':'Satin','Boots':'Leather'}.get(key,'Default')
        item.color = {'Hoodie':(.48,.127,.035),'Shorts':(.046,.115,.22),
                      'Skirt':(.16,.035,.105),'Boots':(.088,.028,.012),'Shirt':(.024,.32,.29),'Dress':(.49,.046,.092),
                      'Trousers':(.025,.053,.12),'Jacket':(.32,.115,.036),
                      'Earrings':(.88,.52,.09),'Hat':(.4,.2,.075)}.get(key,(.027,.013,.009))


def choose_style(p,name):
    if name and name not in STYLES:
        raise ValueError('Unknown hairstyle')
    for style in STYLES:
        p.items[style].worn = style==name
    if name:
        p.selected = name


def record(item):
    return dict(name=item.name,binding=item.binding,clearance=item.clearance,volume=item.volume,texture=item.texture,fabric=item.fabric,color=list(item.color),size=item.size,offset=list(item.offset),worn=item.worn)


def dump(p):
    data = {k:getattr(p,k) for k in FIELDS}
    data.update(custom=p.custom,version=1,iris=list(p.iris),skin=list(p.skin),items=[record(i) for i in p.items])
    return json.dumps(data,indent=2,allow_nan=False)


def restore(p,data,partial=False):
    if data['version']!=1:
        raise ValueError('Unsupported preset version')
    p.custom = data.get('custom','')
    if p.custom:
        garment.fit(p,json.loads(p.custom))
    for k in FIELDS:
        if k=='density' and k not in data:
            p.density = 'Standard'
        elif k in ['waist','chest','iris_size','pupil_size','skin_image','skin_roughness','iris','variation'] + LIMBS + PORTRAIT and k not in data:
            p.property_unset(k)
        else:
            setattr(p,k,data[k])
    if not partial:
        for item in p.items:
            item.worn = False
            item.binding = ''
            item.clearance = 0
    for row in data['items']:
        item = p.items[row['name']]
        if item.name in SLOTS[1:]:
            item.binding = row.get('binding','')
            if item.binding:
                garment.fit(p,json.loads(item.binding))
        item.clearance = row.get('clearance',0)
        item.volume = row.get('volume',.5)
        item.texture = row.get('texture',.6)
        item.fabric = row.get('fabric','Default')
        for k in ('color','size','offset','worn'):
            setattr(item,k,row[k])


def export(context,rig,path,fmt):
    selected = context.selected_objects
    original = context.object
    select(context,rig)
    try:
        for obj in rig.children:
            if obj.get('figden_part') or obj.get('figden_animation_part'):
                obj.select_set(True)
        path = str(Path(path).with_suffix('.'+fmt.lower()))
        if fmt=='OBJ':
            result = bpy.ops.wm.obj_export(filepath=path,export_selected_objects=True)
        elif fmt=='FBX':
            result = bpy.ops.export_scene.fbx(filepath=path,use_selection=True,add_leaf_bones=False,use_armature_deform_only=True)
        else:
            result = bpy.ops.export_scene.gltf(filepath=path,use_selection=True,
                         export_format='GLB' if fmt=='GLB' else 'GLTF_SEPARATE')
        if 'FINISHED' not in result:
            raise ValueError('Export cancelled')
    finally:
        bpy.ops.object.select_all(action='DESELECT')
        for obj in selected:
            obj.select_set(True)
        context.view_layer.objects.active = original


class FIGDEN_OT_action(bpy.types.Operator):
    bl_idname = 'figden.action'
    bl_label = 'FIGDEN'
    bl_options = {'REGISTER','UNDO'}
    action: StringProperty()
    style: StringProperty()
    filepath: StringProperty(subtype='FILE_PATH')
    check_existing: BoolProperty(default=True,options={'HIDDEN'})

    def invoke(self,context,event):
        if self.action in ('Save','Load','Save asset','Import asset','Export','Skin UV'):
            p = context.scene.figden
            self.filepath = 'FIGDEN_skin.svg' if self.action=='Skin UV' else 'FIGDEN.'+(p.format.lower() if self.action=='Export' else 'json')
            context.window_manager.fileselect_add(self)
            return {'RUNNING_MODAL'}
        return self.execute(context)

    def execute(self,context):
        p = context.scene.figden
        init(p)
        rig = current(context)
        a = self.action
        if a in ('Enter pose','Exit pose','Export','Hands','KeyHands','Face pose','Key face') and context.object:
            target = context.object
            if target.get('figden_animation_part'):
                target = target.parent
            if target and target.get('figden_animation'):
                rig = target
        path = Path(bpy.path.abspath(self.filepath))
        before = dump(p)
        try:
            if a in ('Update','Read character','Pose','Rigify','Animate','Export','Hands','KeyHands','Face pose','Key face') and not rig:
                raise ValueError('Select a FIGDEN rig or generated mesh')
            if a=='Foot step':
                if not rig or context.mode!='POSE':
                    raise ValueError('Select the native rig in Pose Mode')
                foot.pose(context,rig,p)
                return {'FINISHED'}
            if a in ('Match IK','Match FK'):
                if not rig or context.mode!='POSE':
                    raise ValueError('Select the native rig in Pose Mode')
                controls.switch(context,rig,self.style,a=='Match IK')
                return {'FINISHED'}
            if a in ('Enter pose','Exit pose','Key body','Reset body'):
                if not rig:
                    raise ValueError('Select a FIGDEN armature or mesh')
                if a=='Enter pose':
                    select(context,rig)
                    rig.show_in_front = True
                    rig.data.display_type = 'STICK'
                    bpy.ops.object.mode_set(mode='POSE')
                elif a=='Exit pose':
                    bpy.ops.object.mode_set(mode='OBJECT')
                elif a=='Key body':
                    controls.key_pose(rig)
                else:
                    controls.reset(rig)
                return {'FINISHED'}
            if a in ('Check fit','Suggest gap'):
                if not rig:
                    raise ValueError('Select a generated character')
                lines = (fitcheck.check(context,rig) if a=='Check fit' else
                         fitcheck.suggest(context,rig,p,before))
                p.fit_report = '\n'.join([f'{rig.name} · frame {context.scene.frame_current}']+lines)
                return {'FINISHED'}
            if a=='Refresh wardrobe':
                return {'FINISHED'}
            if a=='Scan':
                skipped = catalog.scan(p,icons)
                self.report({'INFO'},f'{len(p.entries)} records, {skipped} skipped')
                return {'FINISHED'}
            if a=='Browse':
                root = catalog.directory(p)
                if str(root)!=p.indexed_folder or not path.resolve().is_relative_to(root):
                    raise ValueError('Refresh the current library folder')
                entry = next((e for e in p.entries if e.path==str(path)),None)
                if not entry or path.is_symlink():
                    raise ValueError('Refresh the catalog first')
                a = 'Load' if entry.kind=='Characters' else 'Import asset'
            if a=='Reset':
                for k in FIELDS:
                    p.property_unset(k)
                p.custom = ''
                p.items.clear()
                init(p)
            elif a=='Hair':
                choose_style(p,self.style)
            elif a=='Outfit':
                for item in p.items:
                    if ASSETS[item.name]=='Clothing':
                        item.worn = item.name in OUTFITS[p.outfit]
                p.query = ''
                p.category = 'Clothing'
            elif a=='Randomize':
                for k in BODY+FACE:
                    setattr(p,k,random.uniform(-.8,.8))
                p.height = random.uniform(1.53,2)
                p.age = random.randint(18,75)
                p.form = random.choice(['Female','Male'])
                p.skin = random.choice([(.18,.063,.033),(.6,.34,.2),(.085,.029,.016),(.39,.165,.085)])
            elif a in ('Create','Update'):
                build(context,p,rig if a=='Update' else None,dump(p))
                p.fit_report = ''
            elif a=='Read character':
                restore(p,json.loads(rig['preset']))
            elif a=='Bind':
                if not rig or not p.source or p.source.type!='MESH':
                    raise ValueError('Select FIGDEN and choose an aligned mesh')
                data = garment.bind(context,rig,p.source,p)
                garment.fit(p,data)
                if p.slot=='Custom':
                    p.custom = json.dumps(data)
                else:
                    p.items[p.slot].binding = json.dumps(data)
                p.selected = p.slot
                p.items[p.slot].worn = True
            elif a in ('Face pose','Key face'):
                face.apply(rig,p,keyframe=a=='Key face')
            elif a in ('Hands','KeyHands'):
                pose_hand(rig,p,key=a=='KeyHands')
            elif a=='Pose':
                pose(rig,p.stance)
            elif a=='Sculpt':
                if not rig:
                    raise ValueError('Select the original character or one of its meshes')
                sculpt.create(context,rig,p.sculpt_resolution)
            elif a=='Animate':
                rigify_copy(context,rig)
            elif a=='Rigify':
                metarig(context,rig)
            elif a=='Clear image':
                p.skin_image = ''
            elif a in ('Skin UV','Make skin'):
                if not rig:
                    raise ValueError('Select an original FIGDEN character')
                skin = next(o for o in rig.children if o.get('figden_part')=='Skin')
                if a=='Skin UV':
                    uv.layout(skin.data,path.with_suffix('.svg'))
                else:
                    p.skin_image = uv.skin_image(skin.data,p,skin.get('figden_core_uv')).name
            elif a=='Export':
                export(context,rig,path,p.format)
            elif a in ('Save','Save asset'):
                payload = before
                if a=='Save asset':
                    item = p.items[p.selected]
                    binding = p.custom if item.name=='Custom' else item.binding
                    if item.name in SLOTS and not binding:
                        raise ValueError('This custom slot is empty')
                    row = record(item)
                    if item.name in SLOTS:
                        row.update(name='Custom',binding='')
                    payload = json.dumps(dict(version=1,custom=binding,items=[row]),indent=2)
                path.write_text(payload,encoding='utf8')
            elif a in ('Load','Import asset'):
                data = json.loads(path.read_text(encoding='utf8'))
                kind,_ = catalog.classify(data)
                if (a=='Load') != (kind=='Characters'):
                    raise ValueError('Choose a matching FIGDEN character or asset file')
                if a=='Import asset':
                    row = data['items'][0]
                    row['worn'] = True
                    previous = json.loads(before)
                    if row['name'] in SLOTS:
                        binding = data.get('custom') or row.get('binding')
                        if not binding:
                            raise ValueError('Missing garment data')
                        row['name'] = p.slot
                        if p.slot=='Custom':
                            previous['custom'] = binding
                        else:
                            row['binding'] = binding
                    data = dict(previous,items=[row],version=data['version'])
                restore(p,data,partial=a=='Import asset')
                if a=='Import asset':
                    p.selected = row['name']
                    if row['name'] in STYLES:
                        choose_style(p,row['name'])
            else:
                raise ValueError('Unknown action')
        except Exception as exc:
            restore(p,json.loads(before))
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        return {'FINISHED'}


LIVE = ['height'] + BODY + FACE + ['expression']


class FIGDEN_OT_preview(bpy.types.Operator):
    bl_idname = 'figden.preview'
    bl_label = 'Live body and face preview'
    bl_description = 'Preview the selected character from its saved settings in rest pose'
    bl_options = {'UNDO'}
    session = None
    height: FloatProperty(name='Height', min=1.35, max=2.25, default=1.75, unit='LENGTH')
    expression: choices(['Neutral','Smile','Frown','Blink'])

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT' and current(context) is not None

    def values(self):
        return {name: getattr(self, name) for name in LIVE}

    def invoke(self, context, event):
        try:
            self.session = Preview(current(context))
            for name in LIVE:
                setattr(self, name, self.session.original.get(name,0.))
            self.session.draw(self.values())
            return context.window_manager.invoke_props_dialog(self, width=390)
        except Exception as exc:
            self.cancel(context)
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}

    def check(self, context):
        if self.session:
            self.session.draw(self.values())
            context.area.tag_redraw()
        return True

    def draw(self, context):
        ui = self.layout
        ui.label(text='Rest pose • OK rebuilds the selected character')
        ui.prop(self, 'height', slider=True)
        for title, controls in [('Body', BODY), ('Face', FACE)]:
            box = ui.box()
            box.label(text=title)
            for key in controls:
                box.prop(self, key, slider=True)
        ui.prop(self, 'expression', expand=True)

    def cancel(self, context):
        if self.session:
            self.session.close()
            self.session = None

    def execute(self, context):
        p = context.scene.figden
        init(p)
        before = dump(p)
        try:
            session = self.session or Preview(current(context))
            self.cancel(context)
            restore(p, session.values(self.values()))
            build(context, p, session.rig, dump(p))
        except Exception as exc:
            restore(p, json.loads(before))
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        return {'FINISHED'}


for key in BODY + FACE:
    FIGDEN_OT_preview.__annotations__[key] = FloatProperty(name=key.replace('_',' ').title(), min=-1, max=1)


def button(layout,action,label=None):
    layout.operator('figden.action',text=label or action).action = action


class FIGDEN_PT_panel(bpy.types.Panel):
    bl_idname = 'FIGDEN_PT_panel'
    bl_label = 'FIGDEN Character Studio'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'FIGDEN'

    def draw(self,context):
        p = context.scene.figden
        ui = self.layout
        if context.mode=='POSE' and (current(context) or context.object.get('figden_animation')):
            controls.panel(ui,context.object,button,p)
            return
        if context.mode!='OBJECT':
            ui.label(text='Switch to Object Mode')
            return
        row = ui.row(align=True)
        button(row,'Create','New character')
        button(row,'Update','Update selected')
        button(ui,'Read character','Read selected settings')
        ui.operator('figden.preview', icon='HIDE_OFF')
        grid = ui.grid_flow(columns=2,align=True)
        for tab in TABS:
            grid.prop_enum(p,'tab',tab)
        tab = p.tab
        if tab=='Library':
            catalog.draw(ui,p,icons)
        elif tab=='Character':
            ui.prop(p,'form',expand=True)
            ui.prop(p,'density',text='Body mesh')
            ui.prop(p,'detail')
            box = ui.box()
            box.label(text='Separate unrigged skin')
            box.prop(p,'sculpt_resolution')
            button(box,'Sculpt','Create sculpt copy')
            for pair in [('Randomize','Reset'),('Save','Load')]:
                row = ui.row()
                for op in pair:
                    button(row,op)
        elif tab in ('Body','Face','Skin'):
            for k in {'Body':['height']+BODY,'Face':['expression','iris','iris_size','pupil_size']+FACE,'Skin':['age','skin','variation','skin_roughness']}[tab]:
                ui.prop(p,k,slider=True)
            if tab=='Face':
                box = ui.box()
                box.label(text='Facial animation')
                box.prop(p,'face_pose',text='')
                if p.face_pose=='Custom':
                    for channel in face.CHANNELS:
                        box.prop(p,channel,slider=True)
                button(box,'Face pose','Apply expression')
                button(box,'Key face','Apply and key expression')
            if tab=='Skin':
                ui.prop(p,'skin_size',text='Texture size')
                button(ui,'Make skin','Generate packed skin image')
                ui.prop_search(p,'skin_image',bpy.data,'images',text='Image')
                if p.skin_image:
                    ui.label(text='Update selected to apply the image')
                    button(ui,'Clear image','Use procedural color')
                button(ui,'Skin UV','Export skin UV guide')
        elif tab in ('Clothing','Hair'):
            if any(key not in p.items for key in ASSETS):
                button(ui,'Refresh wardrobe','Refresh wardrobe')
                return
            if tab=='Clothing':
                box = ui.box()
                button(box,'Check fit','Check outfit intersections')
                if p.fit_report:
                    box.label(text='Last check · face pairs')
                    for line in p.fit_report.splitlines():
                        box.label(text=line)
                ui.prop(p,'outfit')
                button(ui,'Outfit','Select outfit')
                ui.prop(p,'category',text='')
                ui.prop(p,'ease')
                ui.prop(p,'source')
                ui.prop(p,'slot',text='Target slot')
                button(ui,'Bind','Bind aligned mesh to slot')
            if tab=='Hair':
                button(ui,'Hair','Remove hairstyle')
            ui.prop(p,'query',icon='VIEWZOOM')
            grid = ui.grid_flow(columns=2,even_columns=True)
            for item in p.items:
                cat = ASSETS[item.name]
                if (cat=='Hair') != (tab=='Hair') or p.query.lower() not in item.name.lower():
                    continue
                if tab=='Clothing' and not collection.visible(item.name,p.category,cat):
                    continue
                box = grid.box()
                if item.name in icons:
                    box.template_icon(icon_value=icons[item.name].icon_id,scale=4)
                if item.name in STYLES:
                    op = box.operator('figden.action',text=item.name,depress=item.worn)
                    op.action = 'Hair'
                    op.style = item.name
                else:
                    box.prop(item,'worn',text=item.name,toggle=True)
            ui.prop(p,'selected',text='Edit')
            item = p.items[p.selected]
            ui.prop(item,'color')
            if item.name in STYLES:
                ui.prop(item,'volume',slider=True)
                ui.prop(item,'texture',slider=True)
            if ASSETS[item.name]=='Clothing':
                ui.prop(item,'fabric')
                ui.prop(item,'clearance',slider=True)
                button(ui,'Suggest gap','Suggest layer clearance')
            ui.prop(item,'size')
            ui.prop(item,'offset')
            row = ui.row()
            button(row,'Save asset')
            button(row,'Import asset')
        elif tab=='Rigging':
            button(ui,'Enter pose','Pose full rig')
            ui.prop(p,'stance')
            button(ui,'Pose','Apply arm pose')
            box = ui.box()
            box.label(text='Hand poses')
            box.prop(p,'hand_side',expand=True)
            box.prop(p,'gesture',text='')
            if p.gesture=='Custom':
                for digit in DIGITS:
                    box.prop(p,'bend_'+digit,slider=True)
            button(box,'Hands','Apply hand pose')
            button(box,'KeyHands','Apply and key hand pose')
            button(ui,'Rigify','Create fitted Rigify metarig')
            button(ui,'Animate','Create bound Rigify copy')
        else:
            ui.prop(p,'format')
            button(ui,'Export','Export selected character')


classes = (catalog.CatalogEntry,FigItem,FigSettings,FIGDEN_OT_action,FIGDEN_OT_preview,FIGDEN_PT_panel)


def register():
    global icons
    icons = bpy.utils.previews.new()
    for name,encoded in thumbs.DATA.items():
        preview = icons.new(name)
        preview.image_size = (64,64)
        preview.image_pixels_float = [v/255 for v in zlib.decompress(base64.b64decode(encoded))]
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.figden = PointerProperty(type=FigSettings)


def unregister():
    del bpy.types.Scene.figden
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    bpy.utils.previews.remove(icons)
