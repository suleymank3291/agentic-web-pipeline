from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

SCRIPT = Path(__file__).parents[1] / "yerel-element-ayir.py"
SPEC = importlib.util.spec_from_file_location("yerel_element_ayir", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class YerelElementAyirTests(unittest.TestCase):
    def test_slugify_handles_turkish_and_spaces(self) -> None:
        self.assertEqual(MODULE.slugify("Sağ Kahve + El/Kol"), "sag-kahve-el-kol")

    def test_component_at_keeps_anchor_component(self) -> None:
        mask = np.zeros((12, 12), dtype=bool)
        mask[1:4, 1:4] = True
        mask[7:11, 7:11] = True
        selected = MODULE.component_at(mask, [2, 2])
        self.assertEqual(int(selected.sum()), 9)
        self.assertTrue(selected[2, 2])
        self.assertFalse(selected[8, 8])

    def test_fill_enclosed_holes_does_not_fill_exterior(self) -> None:
        mask = np.zeros((12, 12), dtype=bool)
        mask[2:10, 2:10] = True
        mask[5:7, 5:7] = False
        mask[2:5, 8] = False
        filled = MODULE.fill_enclosed_holes(mask)
        self.assertTrue(filled[5, 5])
        self.assertFalse(filled[3, 8])

    def test_manifest_validation_resolves_relative_source(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            Image.new("RGB", (20, 30), "red").save(root / "source.jpg")
            manifest_path = root / "manifest.json"
            manifest = {
                "media_root": ".",
                "files": [
                    {
                        "source": "source.jpg",
                        "targets": [
                            {
                                "name": "Kupa",
                                "box": [1, 2, 19, 29],
                                "anchor": [10, 10],
                            }
                        ],
                    }
                ],
            }
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            _, files = MODULE.validate_manifest(manifest, manifest_path)
            self.assertEqual(files[0]["size"], [20, 30])
            self.assertEqual(files[0]["targets"][0]["name"], "kupa")

    def test_manifest_validation_rejects_out_of_bounds_box(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            Image.new("RGB", (20, 30), "red").save(root / "source.jpg")
            manifest_path = root / "manifest.json"
            manifest = {
                "files": [
                    {
                        "source": "source.jpg",
                        "targets": [
                            {
                                "name": "bad",
                                "box": [0, 0, 21, 30],
                                "anchor": [5, 5],
                            }
                        ],
                    }
                ]
            }
            with self.assertRaises(MODULE.ToolError):
                MODULE.validate_manifest(manifest, manifest_path)

    def test_saved_cutout_preserves_opaque_source_rgb(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            yy, xx = np.mgrid[:20, :20]
            source = np.dstack([xx * 10, yy * 10, (xx + yy) * 5]).astype(np.uint8)
            mask = np.zeros((20, 20), dtype=bool)
            mask[4:16, 5:15] = True
            target = {
                "name": "test",
                "anchor": [10, 10],
                "fill_holes": True,
                "feather": 0.6,
                "padding": 2,
            }
            entry = MODULE.save_cutout(
                source, mask, target, root, 0.99, root / "source.jpg"
            )
            self.assertTrue(entry["rgb_source_identical"])
            self.assertEqual(entry["alpha_min"], 0)
            self.assertEqual(entry["alpha_max"], 255)
            with Image.open(entry["output"]) as opened:
                self.assertEqual(opened.mode, "RGBA")


if __name__ == "__main__":
    unittest.main()
