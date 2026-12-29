import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / ".agents/skills/master-video-editing-lb"
sys.path.insert(0, str(BASE / "scripts"))
import inventory


class Inventory(unittest.TestCase):
    def test_duplicates_and_gaps(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/"session").mkdir()
            for f in ["photo.JPG", "session/copy.jpg"]:
                (root/f).write_bytes(b"equal")
            (root/"session/photo.JPG").write_bytes(b"other")
            (root/"notes.txt").write_text("private")
            (root/"bad.mp4").touch()
            result = inventory.scan(root)
            self.assertEqual(result["counts"], {"indexed":3,"unsupported":1,"empty":1})
            self.assertEqual(result["duplicate_groups"], [["photo.JPG","session/copy.jpg"]])
            self.assertEqual(result["unique_media"], 2)
            self.assertEqual(len(result["items"]), 5)

    def test_link(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            try:
                (root/"loop").symlink_to(root, target_is_directory=True)
            except OSError:
                # Unprivileged Windows accounts can lack symlink permission.
                (root/"loop").touch()
                with mock.patch.object(inventory.stat, "S_ISLNK", return_value=True):
                    self.assertEqual(inventory.scan(root)["counts"], {"skip":1})
                return
            self.assertEqual(inventory.scan(root)["counts"], {"skip":1})

    def test_wrong_root(self):
        with self.assertRaises(ValueError):
            inventory.scan(Path(__file__))
