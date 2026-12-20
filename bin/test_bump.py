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
        published = {"tag_name": "v3.10-gsync-rc3", "draft": False, "assets": [asset],
                     "published_at": "2026-12-07T01:57:46Z", "id": 3}
        draft = {**published, "draft": True}
        test = {**published, "tag_name": "brew-tap-test-fixture"}
        data = b"signed app archive fixture"
        asset["digest"] = f"sha256:{hashlib.sha256(data).hexdigest()}"
        with tempfile.TemporaryDirectory() as temporary:
            formula = Path(temporary) / "vice-gsync.rb"
            original = (Path(__file__).resolve().parents[1] / "Formula/vice-gsync.rb").read_text()
            formula.write_text(original)
            with patch.object(bump, "FORMULA_PATH", formula), \
                    patch.object(bump, "releases", return_value=[draft, test]) as releases, \
                    patch.object(bump, "urlopen", side_effect=lambda *args, **kwargs: io.BytesIO(data)) as download:
                with self.assertRaisesRegex(ValueError, "No published"):
                    bump.main()
                self.assertEqual(formula.read_text(), original)
                download.assert_not_called()
                releases.return_value.append(published)
                bump.main()
                self.assertIn('version "3.10-gsync-rc3"', formula.read_text())
                self.assertIn(hashlib.sha256(data).hexdigest(), formula.read_text())
                download.reset_mock()
                bump.main()
                download.assert_not_called()
                asset["digest"] = "sha256:" + "0" * 64
                before = formula.read_text()
                with self.assertRaisesRegex(ValueError, "digest mismatch"):
                    bump.main()
                self.assertEqual(formula.read_text(), before)
                download.reset_mock()
                asset["browser_download_url"] = "https://example.com/untrusted.tar.gz"
                with self.assertRaisesRegex(ValueError, "URL"):
                    bump.main()
                download.assert_not_called()

    def test_selects_publication_time_then_id_independent_of_list_order(self):
        old = {"tag_name": "v3.10-rc4", "draft": False, "prerelease": False,
               "published_at": "2026-12-07T15:12:26Z", "id": 10,
               "created_at": "2026-12-07T20:00:00Z",
               "assets": [{"name": "vice-gsync-3.10-macos-arm64-abcdef.tar.gz"}]}
        newest = {**old, "tag_name": "v3.10-rc5", "prerelease": True,
                  "published_at": "2026-12-07T21:26:29Z", "id": 5,
                  "created_at": "2026-12-07T19:29:45Z"}
        tied = {**newest, "tag_name": "v3.10-rc6", "id": 6}
        excluded = [{**tied, "draft": True, "id": 7},
                    {**tied, "assets": [], "id": 8},
                    {**tied, "tag_name": "brew-tap-test-fixture", "id": 9}]
        for items in ([old, newest, tied, *excluded], [*excluded, tied, newest, old]):
            with self.subTest(items=items):
                self.assertEqual(bump.select_release(items), tied)
        self.assertIsNone(bump.select_release(excluded))

    def test_fetches_all_pages_with_token(self):
        first = io.BytesIO(b'[{"id": 1}]')
        first.headers = {"Link": '<https://api.github.com/repos/muhmi/vice-gsync/releases?page=2>; rel="next"'}
        second = io.BytesIO(b'[{"id": 2}]')
        second.headers = {}
        with patch.dict("os.environ", {"GITHUB_TOKEN": "fixture-token"}), \
                patch.object(bump, "urlopen", side_effect=[first, second]) as fetch:
            self.assertEqual(bump.releases(), [{"id": 1}, {"id": 2}])
        self.assertEqual(fetch.call_args_list[1].args[0].full_url,
                         "https://api.github.com/repos/muhmi/vice-gsync/releases?page=2")
        for call in fetch.call_args_list:
            self.assertEqual(call.args[0].get_header("Authorization"), "Bearer fixture-token")


if __name__ == "__main__":
    unittest.main()
