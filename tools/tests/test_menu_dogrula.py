import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "menu-dogrula.py"
SPEC = importlib.util.spec_from_file_location("menu_dogrula", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class MenuDogrulaTests(unittest.TestCase):
    def test_flattens_three_supported_shapes(self):
        shapes = [
            {"categories": [{"title": "Burger", "prods": [{"name": "Z", "price": "10 TL", "img": "z.jpg"}]}]},
            [{"baslik": "Cay", "urunler": [{"baslik": "Assam", "fiyat": 10, "gorsel": "assam.jpg"}]}],
            [{"ad": "Kruvasan", "kategori": "Firindan", "fiyat": "20 TL", "gorsel": "k.jpg"}],
        ]
        expected = [("Z", "Burger"), ("Assam", "Cay"), ("Kruvasan", "Firindan")]
        for data, pair in zip(shapes, expected):
            products, _, issues = MODULE.flatten_menu(data)
            self.assertFalse(issues)
            self.assertEqual((products[0].name, products[0].category), pair)

    def test_valid_fixture_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "gorseller").mkdir()
            (root / "ham").mkdir()
            (root / "gorseller" / "z.jpg").write_bytes(b"jpeg")
            (root / "ham" / "raw.json").write_text("{}", encoding="utf-8")
            (root / "menu.txt").write_text("Burger / Z / 10 TL", encoding="utf-8")
            menu = {"categories": [{"title": "Burger", "prods": [{"name": "Z", "price": "10 TL", "img": "z.jpg"}]}]}
            counts = {
                "sources": [{"name": "YS", "method": "API total", "observed_count": 1, "raw_count": 1, "differences": []}],
                "reconciliation": {"input_count": 1, "final_count": 1, "differences": []},
                "category_order": ["Burger"],
            }
            (root / "menu.json").write_text(json.dumps(menu), encoding="utf-8")
            (root / "ham" / "sayim.json").write_text(json.dumps(counts), encoding="utf-8")

            products, categories, shape_issues = MODULE.flatten_menu(menu)
            product_issues, _ = MODULE.validate_products(products)
            image_issues, _ = MODULE.validate_images(root, root / "gorseller", products)
            count_issues, _ = MODULE.validate_counts(root / "ham" / "sayim.json", len(products), categories)
            support_issues = MODULE.check_supporting_files(root, root / "ham" / "sayim.json")
            self.assertEqual(shape_issues + product_issues + image_issues + count_issues + support_issues, [])

    def test_unexplained_count_and_remote_image_fail(self):
        menu = [{"ad": "A", "kategori": "K", "fiyat": 0, "gorsel": "https://example.com/a.jpg"}]
        products, _, _ = MODULE.flatten_menu(menu)
        product_issues, _ = MODULE.validate_products(products)
        with tempfile.TemporaryDirectory() as temp:
            image_issues, _ = MODULE.validate_images(Path(temp), Path(temp) / "gorseller", products)
        codes = {issue.code for issue in product_issues + image_issues}
        self.assertIn("PRICE", codes)
        self.assertIn("REMOTE_IMAGE", codes)
        self.assertIn("IMAGE_COUNT", codes)

        issues = MODULE.validate_differences([], 2, "reconciliation")
        self.assertTrue(any(issue.code == "COUNT_DIFF" for issue in issues))

    def test_cli_writes_pass_report(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "gorseller").mkdir()
            (root / "ham").mkdir()
            (root / "gorseller" / "z.jpg").write_bytes(b"jpeg")
            (root / "ham" / "raw.json").write_text("{}", encoding="utf-8")
            (root / "menu.txt").write_text("Burger / Z / 10 TL", encoding="utf-8")
            menu = {"categories": [{"title": "Burger", "prods": [{"name": "Z", "price": "10 TL", "img": "z.jpg"}]}]}
            counts = {
                "sources": [{"name": "YS", "method": "API total", "observed_count": 1, "raw_count": 1, "differences": []}],
                "reconciliation": {"input_count": 1, "final_count": 1, "differences": []},
                "category_order": ["Burger"],
            }
            (root / "menu.json").write_text(json.dumps(menu), encoding="utf-8")
            (root / "ham" / "sayim.json").write_text(json.dumps(counts), encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(root)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = (root / "dogrulama-raporu.txt").read_text(encoding="utf-8")
            self.assertIn("STATUS: PASS", report)


if __name__ == "__main__":
    unittest.main()
