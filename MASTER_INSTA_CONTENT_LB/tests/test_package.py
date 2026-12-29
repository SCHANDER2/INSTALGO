import re
import unittest
from pathlib import Path


class Package(unittest.TestCase):
    def test_portability(self):
        folder = Path(__file__).resolve().parents[1] / ".agents" / "skills" / "master-insta-content-lb"
        source = (folder / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(source.startswith("---\nname: " + folder.name + "\n"))
        self.assertIn("\ndescription: ", source)
        self.assertNotIn("[TODO", source)
        self.assertIn("$" + folder.name, (folder / "agents" / "openai.yaml").read_text(encoding="utf-8"))
        for link in re.findall(r"\]\(([^)]+)\)", source):
            if not link.startswith("https://"):
                target = (folder / link).resolve()
                self.assertTrue(target.is_relative_to(folder))
                self.assertTrue(target.is_file(), link)
        self.assertTrue((folder / "references/field-notes.md").is_file())
