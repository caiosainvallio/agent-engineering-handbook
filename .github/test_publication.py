"""Local publication controls. No credentials or external writes."""
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import publication as pub


class Publication(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        env = patch.dict(os.environ, VERSION="v0.9.0", GITHUB_REF="refs/heads/main",
                         GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_SHA="a"*40,
                         GITHUB_REPOSITORY="sample/book", PAGE_URL="https://example.org/book/")
        env.start()
        self.addCleanup(env.stop)
        Path(".github").mkdir()
        Path(".github/downloads.txt").write_text("kits/demo.zip\n")
        (pub.SITE / "kits").mkdir(parents=True)
        (pub.SITE / "index.html").write_text('<a href="./">Livro</a>')
        with ZipFile(pub.SITE / "kits/demo.zip", "w") as z:
            z.writestr("test.txt", "demo")

    def test_versions(self):
        pub.check_version("v0.10.0", ["v0.9.1"])
        for tag in ("0.9.0", "v01.2.3", "v1.0", "v1.0.0-rc", "v0.8.2", "v0.9.0", "v1.0.0\n"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                pub.check_version(tag, ["v0.9.0"])

    def test_no_push_no_other_branch_no_stale_commit(self):
        for key, val in (("GITHUB_EVENT_NAME", "push"), ("GITHUB_EVENT_NAME", "pull_request"),
                         ("GITHUB_REF", "refs/heads/topic"), ("GITHUB_SHA", "b"*40)):
            with patch.dict(os.environ, {key: val}), patch.object(pub, "gh", return_value="a"*40):
                with self.assertRaises(ValueError):
                    pub.preflight()

    def test_missing_and_unlisted_downloads(self):
        extra = pub.SITE / "other.zip"
        extra.write_bytes(b"other")
        with self.assertRaises(ValueError):
            pub.package()
        extra.unlink()
        (pub.SITE / "kits/demo.zip").unlink()
        with self.assertRaises(ValueError):
            pub.package()

    def test_offline_site_and_integrity(self):
        pub.package()
        with ZipFile(pub.OUT / pub.BOOK) as z:
            self.assertIn(b"./index.html", z.read("index.html"))
        def read(url, timeout):
            name = url.split("/book/")[1].split("?")[0]
            return io.BytesIO((pub.SITE / name).read_bytes())
        with patch.object(pub, "urlopen", side_effect=read):
            pub.verify_site()
            (pub.SITE / "index.html").write_text("previous")
            with patch.object(pub.time, "sleep"), self.assertRaises(ValueError):
                pub.verify_site()
        with patch.dict(os.environ, VERSION="v0.9.1"), self.assertRaises(ValueError):
            pub.validate()
        (pub.OUT / "demo.zip").write_bytes(b"stale")
        with self.assertRaises(ValueError):
            pub.validate()

    def test_release_digest(self):
        pub.package()
        assets = [{"name": name, "digest": "sha256:" + h, "state": "uploaded"}
                  for name, h in pub.validate().items()]
        for bad in (False, True):
            if bad:
                assets[0]["digest"] = "wrong"
            reply = ["a"*40, "v0.8.0", "", "created", "a"*40, json.dumps({"draft": False, "assets": assets})]
            with patch.object(pub, "gh", side_effect=reply) as gh:
                if bad:
                    with self.assertRaises(ValueError):
                        pub.publish()
                else:
                    pub.publish()
                self.assertIn("a"*40, gh.call_args_list[3].args)


if __name__ == "__main__":
    unittest.main()
