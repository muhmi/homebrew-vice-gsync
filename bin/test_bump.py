import hashlib
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("bump", Path(__file__).with_name("bump.py"))
bump = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bump)


class BumpTests(unittest.TestCase):
    def test_only_published_non_test_archives_update_the_formula(self):
        asset = {"name": "vice-gsync-3.10-macos-arm64-abcdef.tar.gz",
                 "browser_download_url": "https://github.com/muhmi/vice-gsync/releases/download/v3.10-gsync-rc3/vice-gsync-3.10-macos-arm64-abcdef.tar.gz"}
        published = {"tag_name": "v3.10-gsync-rc3", "draft": False, "assets": [asset]}
        draft = {**published, "draft": True}
        test = {**published, "tag_name": "brew-tap-test-fixture"}
        data = b"signed app archive fixture"
        with tempfile.TemporaryDirectory() as temporary:
            formula = Path(temporary) / "vice-gsync.rb"
            original = (Path(__file__).resolve().parents[1] / "Formula/vice-gsync.rb").read_text()
            formula.write_text(original)
            with patch.object(bump, "FORMULA_PATH", formula), \
                    patch.object(bump, "releases", return_value=[draft, test]) as releases, \
                    patch.object(bump, "urlopen", side_effect=lambda *args, **kwargs: io.BytesIO(data)) as download:
                bump.main()
                self.assertEqual(formula.read_text(), original)
                download.assert_not_called()
                releases.return_value.append(published)
                bump.main()
                self.assertIn('version "3.10-gsync-rc3"', formula.read_text())
                self.assertIn(hashlib.sha256(data).hexdigest(), formula.read_text())
                asset["browser_download_url"] = "https://example.com/untrusted.tar.gz"
                with self.assertRaisesRegex(ValueError, "URL"):
                    bump.main()
                download.assert_called_once()


if __name__ == "__main__":
    unittest.main()
