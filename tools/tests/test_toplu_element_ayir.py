import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

SCRIPT = Path(__file__).parents[1] / "toplu-element-ayir.py"
SPEC = importlib.util.spec_from_file_location("toplu_element_ayir", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class TopluElementAyirTests(unittest.TestCase):
    def test_slug_handles_turkish_and_symbols(self):
        self.assertEqual(MODULE.slug("Çıtır Hamburger #1"), "citir-hamburger-1")
        self.assertEqual(MODULE.slug("🍔"), "element")

    def test_manifest_builds_global_and_file_specific_jobs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            first = root / "masa-1.jpg"
            second = root / "masa-2.png"
            first.touch()
            second.touch()
            manifest = {
                "global_prompts": ["hamburger"],
                "files": {"masa-2.png": ["drink", "hamburger"]},
            }
            jobs = MODULE.build_jobs(root, [first, second], ["fries"], manifest)
            pairs = [(job.relative_source, job.prompt) for job in jobs]
            self.assertEqual(
                pairs,
                [
                    ("masa-1.jpg", "fries"),
                    ("masa-1.jpg", "hamburger"),
                    ("masa-2.png", "fries"),
                    ("masa-2.png", "hamburger"),
                    ("masa-2.png", "drink"),
                ],
            )

    def test_render_cutout_crops_and_preserves_alpha(self):
        source = Image.new("RGB", (100, 80), "#ef4444")
        mask = Image.new("L", (100, 80), 0)
        for y in range(20, 60):
            for x in range(30, 70):
                mask.putpixel((x, y), 255)

        cutout, coverage, reason = MODULE.render_cutout(source, mask, padding=5)
        self.assertIsNone(reason)
        self.assertIsNotNone(cutout)
        self.assertEqual(cutout.size, (50, 50))
        self.assertAlmostEqual(coverage, 0.2)
        self.assertEqual(cutout.mode, "RGBA")
        self.assertEqual(cutout.getchannel("A").getextrema(), (0, 255))

    def test_mask_to_alpha_inverts_white_border(self):
        inverse = Image.new("L", (20, 20), 255)
        for y in range(5, 15):
            for x in range(5, 15):
                inverse.putpixel((x, y), 0)
        alpha = MODULE.mask_to_alpha(inverse, inverse.size)
        self.assertEqual(alpha.getpixel((0, 0)), 0)
        self.assertEqual(alpha.getpixel((10, 10)), 255)

    def test_process_result_writes_transparent_png(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source_path = root / "masa.jpg"
            Image.new("RGB", (60, 40), "#f59e0b").save(source_path)
            mask = Image.new("L", (60, 40), 0)
            for y in range(10, 30):
                for x in range(15, 45):
                    mask.putpixel((x, y), 255)
            encoded = io.BytesIO()
            mask.save(encoded, "PNG")
            job = MODULE.Job(source_path, "masa.jpg", "hamburger")

            with patch.object(
                MODULE, "download_bytes", return_value=encoded.getvalue()
            ):
                entries = MODULE.process_result(
                    job,
                    {
                        "masks": [{"url": "https://example.invalid/mask.png"}],
                        "scores": [0.98],
                        "boxes": [[15, 10, 45, 30]],
                    },
                    root,
                    padding=2,
                    min_score=0.5,
                )

            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0].status, "tamam")
            output = root / str(entries[0].output)
            self.assertTrue(output.exists())
            with Image.open(output) as result:
                self.assertEqual(result.mode, "RGBA")
                self.assertEqual(result.size, (34, 24))

    def test_metadata_fallback_supplies_score_and_box(self):
        urls, scores, boxes = MODULE.extract_result_arrays(
            {
                "masks": [{"url": "https://example.invalid/mask.png"}],
                "metadata": [{"index": 0, "score": 0.91, "box": [0.5, 0.5, 0.2, 0.2]}],
            }
        )
        self.assertEqual(urls, ["https://example.invalid/mask.png"])
        self.assertEqual(scores, [0.91])
        self.assertEqual(boxes, [[0.5, 0.5, 0.2, 0.2]])

    def test_dry_run_needs_no_key_and_makes_no_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            Image.new("RGB", (10, 10), "red").save(root / "masa.jpg")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(root),
                    "--prompt",
                    "hamburger",
                    "--dry-run",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["images"], 1)
            self.assertEqual(payload["requests"], 1)
            self.assertFalse((root.parent / f"{root.name}_elementler").exists())


if __name__ == "__main__":
    unittest.main()
