import tempfile
import unittest
from pathlib import Path

from scripts import package_skill as package_skill_module


VALID_SKILL_MD = """---
name: sample-skill
description: Sample skill used by package_skill regression tests.
---

# Sample Skill
"""


class PackageSkillTests(unittest.TestCase):
    def test_package_skill_rejects_file_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            skill_path = tmp_path / "sample-skill"
            assets_path = skill_path / "assets"
            output_path = tmp_path / "dist"
            assets_path.mkdir(parents=True)
            (skill_path / "SKILL.md").write_text(VALID_SKILL_MD)

            secret_path = tmp_path / "outside-secret.txt"
            secret_path.write_text("host secret")
            (assets_path / "secret-link.txt").symlink_to(secret_path)

            original_validate_skill = package_skill_module.validate_skill
            package_skill_module.validate_skill = lambda _: (True, "Skill is valid!")
            try:
                result = package_skill_module.package_skill(skill_path, output_path)
            finally:
                package_skill_module.validate_skill = original_validate_skill

            self.assertIsNone(result)
            self.assertFalse((output_path / "sample-skill.skill").exists())


if __name__ == "__main__":
    unittest.main()
