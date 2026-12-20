"""Boundary cases for evidence provenance and read-only adapters."""
import csv
from io import BytesIO
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from test_studio import DATA, STAMP, cli, collect, sources


class Provenance(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)

    def test_index_not_matched(self):
        out = self.root / "indexed"
        result = cli("collect", "import", "Instagram", DATA/"reels.csv", "--origin", "public_index",
                     "--source", "cache", "--as-of", STAMP, "--out", out)
        self.assertFalse(result["matched"])
        self.assertFalse((out/"matched.csv").exists())
        src = json.loads((out/"evidence.json").read_text(encoding="utf-8"))["source"]
        self.assertEqual(src["origin"], "public_index")
        self.assertEqual(len(src["details"]["input_sha256"]), 64)

    def test_timestamp_and_offset(self):
        self.assertEqual(collect.utc("2024-01-03T03:30:00+03:30"), "2024-01-03T00:00:00+00:00")
        for value in ("2024-01-03", "2999-01-01T01:00:00Z", "yesterday"):
            with self.assertRaises(ValueError):
                collect.utc(value)

    def test_private_repo_rejected(self):
        with self.assertRaises(ValueError):
            list(sources.extract("github", {"full_name":"a/b","private":True,"forks_count":1}))

    def test_explicit_missing_ids_and_csv(self):
        keys = ["-BCDEFGHIJK", "ZZZZZZZZZZZ"]
        args = SimpleNamespace(provider="youtube", mode="pull", ids=keys, metrics=None)
        with patch.dict(os.environ, {"YOUTUBE_API_KEY":"offline-test"}), patch.object(sources,"request",
             return_value={"items":[{"id":keys[0],"statistics":{"viewCount":"0"}}]}):
            doc = collect.build(args)
        self.assertEqual(doc["source"]["details"]["unavailable_ids"], keys[1:])
        self.assertEqual(doc["observations"][0]["metrics"], {"views":0})
        self.assertEqual(doc["observations"][0]["post_id"], keys[0])
        collect.write(doc, self.root/"out")
        with (self.root/"out"/"counters.csv").open(newline="", encoding="utf-8-sig") as file:
            self.assertEqual(next(csv.DictReader(file))["post_id"], "'"+keys[0])
        self.assertNotIn("offline-test", json.dumps(doc))

    def test_http_error_does_not_echo_content(self):
        fake = HTTPError("https://example.invalid", 403, "private-message", {}, BytesIO(b"private-message"))
        with patch.object(sources, "build_opener") as action:
            action.return_value.open.side_effect = fake
            with self.assertRaises(ValueError) as err:
                sources.request(sources.YT+"videos", {}, {})
        self.assertIn("403", str(err.exception))
        self.assertNotIn("private-message", str(err.exception))

    def test_foreign_object_rejected(self):
        with patch.object(sources, "request", return_value={"full_name":"other/item","private":False,"forks_count":7}):
            with self.assertRaises(ValueError):
                sources.pull("github", ["demo/item"])

    def test_flat_json_and_arabic_digits(self):
        raw = self.root/"example.json"
        raw.write_text(json.dumps([{"post_id":"p1","views":"١٬٢٣٤","avg_watch_s":"۷٫۲"}]), encoding="utf-8")
        out = self.root/"normalized"
        cli("collect","import","Demo",raw,"--origin","fixture","--as-of",STAMP,"--source","sample","--out",out)
        obs = json.loads((out/"evidence.json").read_text(encoding="utf-8"))["observations"][0]
        self.assertEqual(obs["metrics"], {"views":1234,"avg_watch_s":"7.2"})

if __name__ == "__main__":
    unittest.main()
