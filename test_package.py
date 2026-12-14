"""Run with python3 -m unittest test_package."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from package import DOCS, build


class PackagingTest(unittest.TestCase):
    def test_cleanup_after_success_only(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'figden').mkdir()
            (root / 'figden/__init__.py').write_text("bl_info = {'version': (0, 10, 0)}")
            old = {'FIGDEN-0.1.0.zip', 'figden_character_studio_v0.9.0.zip'}
            keep = {'backup.zip', 'figden_character_studio_v0.11.0.zip', 'FIGDEN-0.1.0-copy.zip'}
            current = 'figden_character_studio_v0.10.0.zip'
            for name in old | keep | {current}:
                (root / name).write_bytes(b'original')
            with self.assertRaises(FileNotFoundError):
                build(root)
            for name in old | keep | {current}:
                self.assertEqual((root / name).read_bytes(), b'original')
            for name in DOCS:
                (root / name).touch()
            for _ in range(2):
                with ZipFile(build(root)) as archive:
                    self.assertIsNone(archive.testzip())
                self.assertEqual({p.name for p in root.glob('*.zip')}, keep | {current})
