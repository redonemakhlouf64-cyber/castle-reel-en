import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import config  # noqa: E402


class PlanTests(unittest.TestCase):
    def test_frames_and_timeline(self):
        self.assertEqual(config.FPS, 30)
        self.assertEqual(config.TOTAL_FRAMES, 2970)
        self.assertEqual(config.SHOTS[0]["start_frame"], 0)
        self.assertEqual(config.SHOTS[-1]["end_frame"], config.TOTAL_FRAMES)
        for a, b in zip(config.SHOTS, config.SHOTS[1:]):
            self.assertEqual(a["end_frame"], b["start_frame"])
            self.assertGreater(a["frames"], 0)

    def test_28_shots_and_29_lines(self):
        self.assertEqual(len(config.SHOTS), 28)
        self.assertEqual(len(config.LINES), 29)
        prev = 0.0
        for ln in config.LINES:
            self.assertGreater(ln["start"], prev - 0.2)
            self.assertLess(ln["start"], ln["end"])
            self.assertLessEqual(ln["end"], config.DURATION_S)
            self.assertTrue(ln["text"].isascii(), ln["text"])
            prev = ln["end"]

    def test_render_presets(self):
        f = config.render_plan("final")
        self.assertEqual((f["width"], f["height"], f["samples"]), (1080, 1920, 32))
        p = config.render_plan("preview")
        self.assertEqual((p["width"], p["height"]), (540, 960))
        k = config.render_plan("4k")
        self.assertEqual((k["width"], k["height"]), (2160, 3840))
        self.assertEqual(f["frame_count"], 2970)

    def test_assets_and_captions(self):
        for name in ("DejaVuSans-Bold.ttf", "DejaVuSerif-Bold.ttf"):
            self.assertTrue((ROOT / "assets" / name).exists())
        ass = ROOT / "captions" / "en.ass"
        self.assertTrue(ass.exists())
        txt = ass.read_text()
        self.assertIn("WHAT'S", txt)
        self.assertIn("Dialogue:", txt)
        self.assertGreaterEqual(txt.count("Dialogue:"), 29)

    def test_shards_cover_all_frames(self):
        import render
        for n in (1, 8, 24):
            spans = [render.shard_range(i, n, config.TOTAL_FRAMES) for i in range(n)]
            self.assertEqual(spans[0][0], 0)
            self.assertEqual(spans[-1][1], config.TOTAL_FRAMES)
            for a, b in zip(spans, spans[1:]):
                self.assertEqual(a[1], b[0])


if __name__ == "__main__":
    unittest.main()
