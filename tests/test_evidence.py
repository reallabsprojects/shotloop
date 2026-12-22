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

    def test_truncated_csv_rejected_but_explicit_empty_is_valid(self):
        raw = self.root / "example.csv"
        raw.write_text("post_id,views,likes\np1,40\n", encoding="utf-8")
        out = self.root / "malformed"
        common = ("collect", "import", "Demo", raw, "--origin", "fixture", "--as-of", STAMP, "--source", "demo")
        self.assertIn("Wrong number of CSV columns", cli(*common, "--out", out, ok=False))
        self.assertFalse(out.exists())
        raw.write_text("post_id,views,likes\np1,40,\n", encoding="utf-8")
        cli(*common, "--out", out)
        record = json.loads((out/"evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(record["observations"][0]["metrics"], {"views":40})

    def test_duplicate_json_keys_rejected(self):
        raw = self.root / "ambiguous.json"
        raw.write_text('[{"post_id":"p1","views":20,"views":40}]', encoding="utf-8")
        out = self.root / "malformed"
        args = ("collect", "import", "Demo", raw, "--origin", "fixture", "--as-of", STAMP, "--source", "demo", "--out", out)
        self.assertIn("Duplicate JSON object key", cli(*args, ok=False))
        self.assertFalse(out.exists())
        with self.assertRaisesRegex(ValueError, "Duplicate JSON object key"):
            sources.strict_json('{"items":[{"id":"a","id":"b"}]}')

    def test_hash_and_parse_share_original_bytes(self):
        from hashlib import sha256
        original = b'[{"post_id":"p1","views":40}]'
        raw = self.root / "changing.json"
        raw.write_bytes(original)
        params = SimpleNamespace(provider="Demo", mode="import", file=raw,
            source="fixture", as_of=STAMP, origin="fixture", map=None)
        with patch.object(Path, "read_bytes", return_value=original) as reads:
            with patch.object(Path, "read_text", side_effect=AssertionError("unexpected second input read")):
                doc = collect.build(params)
        self.assertEqual(reads.call_count, 1)
        self.assertEqual(doc["source"]["details"]["input_sha256"], sha256(original).hexdigest())
        self.assertEqual(doc["observations"][0]["metrics"]["views"], 40)

    def test_flat_json_and_arabic_digits(self):
        raw = self.root/"example.json"
        raw.write_text(json.dumps([{"post_id":"p1","views":"١٬٢٣٤","avg_watch_s":"۷٫۲"}]), encoding="utf-8")
        out = self.root/"normalized"
        cli("collect","import","Demo",raw,"--origin","fixture","--as-of",STAMP,"--source","sample","--out",out)
        obs = json.loads((out/"evidence.json").read_text(encoding="utf-8"))["observations"][0]
        self.assertEqual(obs["metrics"], {"views":1234,"avg_watch_s":"7.2"})

if __name__ == "__main__":
    unittest.main()
