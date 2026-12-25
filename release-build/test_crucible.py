"""Exercise the manual release path using tiny local fixtures."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import build
import crucible


def sha(data):
    return hashlib.sha256(data).hexdigest()


class CrucibleTests(unittest.TestCase):
    def test_only_the_reviewed_archive_can_replace_the_base(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "dist"
            archive = root / "korea.sga"
            base = root / "korea-0.9.9.zip"
            recipe = json.loads((build.HERE / "crucible.json").read_bytes())
            cover = b"cover"
            (root / "catalog-flag.webp").write_bytes(cover)
            original = b"original"
            reviewed = b"reviewed"
            details = dict(id="korea", version="0.9.9", cover="cover.webp", author="Original authors")
            member = dict(mod_key="korea", role="civilization", path="korea.sga", sha256=sha(original))
            with zipfile.ZipFile(base, "x") as z:
                z.writestr("korea/garrison.json", json.dumps(dict(
                    bundle_key="korea", members=[member], details=details)))
                z.writestr("korea/korea.sga", original)
                z.writestr("korea/cover.webp", cover)
                z.writestr("korea/START-HERE.txt", "Koreans 0.9.9\n\nImport korea-0.9.7.zip in Garrison 0.2.0 or newer.\n\nCredits")
            recipe["base"].update(zip=build.digest(base), sga=sha(original))
            recipe.update(sga=sha(reviewed), cover_sha256=sha(cover))
            (root / "crucible.json").write_text(json.dumps(recipe))
            with patch.object(build, "HERE", root):
                archive.write_bytes(b"untested")
                with self.assertRaisesRegex(ValueError, "tested Crucible archive"):
                    crucible.package(base, archive, out)
                archive.write_bytes(reviewed)
                result = crucible.package(base, archive, out)
                with self.assertRaisesRegex(ValueError, "Already exists"):
                    crucible.package(base, archive, out)
            with zipfile.ZipFile(result) as z:
                meta = json.loads(z.read("korea/garrison.json"))
                self.assertEqual(meta["details"]["min_garrison"], "0.2.8")
                self.assertEqual(meta["details"]["author"], "Original authors")
                self.assertEqual(z.read("korea/korea.sga"), reviewed)
                text = z.read("korea/START-HERE.txt").decode()
                self.assertIn("Import korea-0.9.10.zip in Garrison 0.2.8 or newer.", text)
                self.assertTrue(text.endswith("Credits"))
            self.assertEqual(build.digest(base), recipe["base"]["zip"])
