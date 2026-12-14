"""Run with Python 3 from the repository root."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
with ZipFile('figden_character_studio_v0.3.0.zip','w',ZIP_DEFLATED) as archive:
    for path in sorted(Path('figden').glob('*.py')):
        archive.write(path)
    for name in ('LICENSE','README.md','TESTING.md','ASSETS.md'):
        archive.write(name,'figden/'+name)
