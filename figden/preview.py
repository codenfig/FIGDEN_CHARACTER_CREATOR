"""Temporary rest-pose geometry for the modal editor. Never change source meshes."""
import json
from types import SimpleNamespace
import bpy
from .build import generate, remove_part


class Preview:
    def __init__(self, rig):
        if rig.data.users > 1 or rig.library or rig.data.library:
            raise ValueError('Choose a local, single-user armature')
        self.rig = rig
        self.original = json.loads(rig['preset'])
        self.hidden = [(o, o.hide_get()) for o in rig.children if o.get('figden_part')]
        self.selected = [o for o, _ in self.hidden if o.select_get()]
        self.active = bpy.context.view_layer.objects.active
        self.objects = {}
        self.last = None

    def values(self, changes):
        return dict(self.original, **changes)

    def draw(self, changes):
        if changes == self.last:
            return
        data = self.values(changes)
        data['items'] = [SimpleNamespace(**item) for item in data['items']]
        # Reuse object identities so selection, visibility and the rig remain untouched.
        seen = set()
        for obj, _ in generate(SimpleNamespace(**data)):
            key = obj['figden_part']
            seen.add(key)
            if key in self.objects:
                old = self.objects[key]
                old.data, obj.data = obj.data, old.data
                remove_part(obj)
            else:
                self.rig.users_collection[0].objects.link(obj)
                obj.parent = self.rig
                obj.hide_render = True
                obj.hide_select = True
                self.objects[key] = obj
        for key in self.objects.keys() - seen:
            remove_part(self.objects.pop(key))
        for obj, hidden in self.hidden:
            if not hidden:
                obj.hide_set(True)
        self.last = changes.copy()

    def close(self):
        for obj in self.objects.values():
            remove_part(obj)
        self.objects.clear()
        for obj, hidden in self.hidden:
            obj.hide_set(hidden)
        for obj in self.selected:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = self.active
