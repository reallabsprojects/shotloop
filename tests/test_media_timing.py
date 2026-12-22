"""Synthetic local FFmpeg tests for containers without stream duration metadata."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_studio import TOOLS


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/ffprobe unavailable")
class MediaTiming(unittest.TestCase):
    def webm(self, root, name, video, audio):
        path = root / (name + ".webm")
        p = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
            f"testsrc2=size=128x72:rate=30:duration={video}", "-f", "lavfi", "-i",
            f"sine=frequency=440:duration={audio}", "-c:v", "libvpx-vp9",
            "-c:a", "libopus", str(path)], capture_output=True, text=True)
        if p.returncode and ("Unknown encoder" in p.stderr or "Encoder not found" in p.stderr):
            self.skipTest("WebM codecs unavailable")
        self.assertEqual(p.returncode, 0, p.stderr)
        return path

    def screen(self, path, expected_status):
        process = subprocess.run([sys.executable, str(TOOLS/"screen.py"), str(path),
            "--sound", "required", "--duration", "2", "--fps", "30"],
            capture_output=True, text=True)
        self.assertEqual(process.returncode, expected_status, process.stderr + process.stdout)
        return json.loads(process.stdout)["before"]

    def test_truncated_audio_fails_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = self.screen(self.webm(Path(tmp), "short-audio", 2, 0.5), 2)
        self.assertIn("audio_length", report["requires_source_review"])
        self.assertFalse(report["contract_met"])
        self.assertLess(report["audio_seconds"], 0.6)

    def test_full_audio_preserves_valid_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = self.screen(self.webm(Path(tmp), "full-audio", 2, 2), 0)
        self.assertTrue(report["contract_met"])
        self.assertAlmostEqual(report["audio_seconds"], 2, delta=.06)

    def test_short_video_container_duration_not_substituted(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = self.screen(self.webm(Path(tmp), "short-video", 1, 2), 2)
        self.assertIn("runtime", report["requires_source_review"])
        self.assertIn("audio_length", report["requires_source_review"])
        self.assertAlmostEqual(report["seconds"], 1, delta=.04)


if __name__ == "__main__":
    unittest.main()
