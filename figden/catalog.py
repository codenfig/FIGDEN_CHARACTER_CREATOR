"""Index user-chosen local FIGDEN folders without file access during panel redraw."""
import json
from pathlib import Path
import bpy
from bpy.props import StringProperty
from .model import ASSETS


class CatalogEntry(bpy.types.PropertyGroup):
    path: StringProperty()
    category: StringProperty()
    kind: StringProperty()
    icon_key: StringProperty()


def directory(p):
    if not p.folder:
        return Path(__file__).resolve().parent / "starter"
    root = Path(bpy.path.abspath(p.folder)).expanduser().resolve()
    if not root.is_dir():
        raise ValueError('Library folder is unavailable')
    return root


def classify(data):
    if not isinstance(data,dict) or data.get('version')!=1 or not data.get('items'):
        raise ValueError('Not a FIGDEN record')
    if 'height' in data and 'form' in data:
        return 'Characters',''
    if len(data['items'])!=1:
        raise ValueError('Expected one asset')
    name = data['items'][0]['name']
    return ASSETS[name],name


def scan(p, icons):
    root = directory(p)
    folders = [root] + sorted(d for d in root.iterdir() if not d.is_symlink() and d.is_dir() and not d.name.startswith('.'))
    p.entries.clear()
    for key in list(icons.keys()):
        if key.startswith('disk:'):
            del icons[key]
    skipped = 0
    for folder in folders:
        for path in sorted(folder.glob('*.json')):
            if path.is_symlink() or not path.is_file():
                continue
            try:
                kind, fallback = classify(json.loads(path.read_text(encoding='utf8')))
            except (ValueError,OSError,KeyError,TypeError,IndexError):
                skipped += 1
                continue
            row = p.entries.add()
            row.path = str(path)
            row.name = path.stem
            row.category = folder.name if folder!=root else 'General'
            row.kind = kind
            row.icon_key = fallback
            png = path.with_suffix('.png')
            if png.is_file() and not png.is_symlink():
                key = 'disk:'+str(png)
                try:
                    icons.load(key,str(png),'IMAGE',force_reload=True)
                    row.icon_key = key
                except (RuntimeError,ValueError,OSError):
                    pass
    p.indexed_folder = str(root)
    p.page = 1
    return skipped


def matches(p):
    term = p.search.strip().casefold()
    return [row for row in p.entries if p.filter_kind in ('All',row.kind)
            and term in (row.name+' '+row.category).casefold()]


def draw(ui,p,icons):
    ui.prop(p,"folder")
    if not p.folder:
        ui.label(text="Bundled examples")
    ui.operator('figden.action',text='Refresh library',icon='FILE_REFRESH').action = 'Scan'
    ui.prop(p,'filter_kind',text='')
    ui.prop(p,'search',icon='VIEWZOOM')
    ui.prop(p,'slot')
    rows = matches(p)
    if not rows:
        ui.label(text='No matching presets or assets')
        return
    pages = (len(rows)+7)//8
    page = min(p.page,pages)
    if pages>1:
        ui.prop(p,'page',text=f'Page (max {pages})')
    grid = ui.grid_flow(columns=2,even_columns=True)
    for row in rows[(page-1)*8:page*8]:
        box = grid.box()
        if row.icon_key in icons:
            box.template_icon(icon_value=icons[row.icon_key].icon_id,scale=5)
        box.label(text=row.category)
        op = box.operator('figden.action',text=row.name)
        op.action = 'Browse'
        op.filepath = row.path
    ui.label(text='Apply with Update selected or New character')
