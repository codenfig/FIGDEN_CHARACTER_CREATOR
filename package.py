"""Build one installer beside this script, then retire older FIGDEN builds."""
import ast
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

INSTALLER = re.compile(r'(?:FIGDEN-|figden_character_studio_v)([0-9]+\.[0-9]+\.[0-9]+)\.zip')
DOCS = ('LICENSE', 'README.md', 'TESTING.md', 'ASSETS.md')


def addon_version(root):
    # Inspect metadata without importing Blender's bpy module.
    module = ast.parse((root / 'figden/__init__.py').read_text(encoding='utf8'))
    for node in module.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == 'bl_info' for t in node.targets
        ):
            version = ast.literal_eval(node.value)['version']
            if len(version) == 3 and all(type(i) is int and i >= 0 for i in version):
                return tuple(version)
    raise ValueError('Expected a three-part FIGDEN version in bl_info')


def build(root):
    version = addon_version(root)
    target = root / ('figden_character_studio_v' + '.'.join(map(str, version)) + '.zip')
    sources = sorted((root / 'figden').glob('*.py'))
    with TemporaryDirectory(dir=root) as directory:
        staged = Path(directory) / target.name
        with ZipFile(staged, 'w', ZIP_DEFLATED) as archive:
            for path in sources:
                archive.write(path, 'figden/' + path.name)
            for path in sorted((root / 'figden' / 'starter').glob('*')):
                if path.suffix in ('.json','.png'):
                    archive.write(path,path.relative_to(root))
            for name in DOCS:
                archive.write(root / name, 'figden/' + name)
        with ZipFile(staged) as archive:
            if 'figden/__init__.py' not in archive.namelist() or archive.testzip() is not None:
                raise ValueError('FIGDEN installer failed verification')
        staged.replace(target)
    print('Built', target.name)
    for path in root.iterdir():
        match = INSTALLER.fullmatch(path.name)
        if not match or path.is_symlink() or not path.is_file():
            continue
        if tuple(map(int, match[1].split('.'))) < version:
            path.unlink()
            print('Removed', path.name)
    return target


if __name__ == '__main__':
    build(Path(__file__).resolve().parent)
