#!/usr/bin/env python3
"""Read-only acceptance validator for menu scrape output."""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlparse


MISSING = object()
MEDIA_EXTENSIONS = {".avif", ".gif", ".jpeg", ".jpg", ".png", ".webp"}
PRODUCT_LIST_KEYS = ("prods", "products", "urunler", "items")
CATEGORY_LIST_KEYS = ("categories", "kategoriler", "sections")
NAME_KEYS = ("name", "ad", "baslik", "title", "urun_adi")
CATEGORY_KEYS = ("kategori", "category", "categoryName", "ust_kategori")
PRICE_KEYS = ("price", "fiyat", "salePrice")
DESCRIPTION_KEYS = ("desc", "aciklama", "description")
IMAGE_KEYS = ("img", "gorsel", "image", "imageUrl", "image_url")


@dataclass
class Product:
    name: Any
    category: Any
    price: Any
    description: Any
    image: Any
    location: str


@dataclass
class Issue:
    severity: str
    code: str
    message: str


def pick(mapping: dict[str, Any], keys: Iterable[str], default: Any = MISSING) -> Any:
    for key in keys:
        if key in mapping:
            return mapping[key]
    return default


def clean_text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def normalized_name(value: str) -> str:
    folded = unicodedata.normalize("NFKD", value.casefold())
    asciiish = "".join(char for char in folded if not unicodedata.combining(char))
    return " ".join(re.findall(r"[a-z0-9]+", asciiish))


def category_label(category: dict[str, Any], index: int) -> str:
    value = pick(category, ("title", "baslik", "name", "ad", "kategori", "category"))
    return clean_text(value) or f"category-{index + 1}"


def product_from(raw: Any, inherited_category: str, location: str) -> Product | None:
    if not isinstance(raw, dict):
        return None
    return Product(
        name=pick(raw, NAME_KEYS),
        category=pick(raw, CATEGORY_KEYS, inherited_category or MISSING),
        price=pick(raw, PRICE_KEYS),
        description=pick(raw, DESCRIPTION_KEYS),
        image=pick(raw, IMAGE_KEYS),
        location=location,
    )


def flatten_menu(data: Any) -> tuple[list[Product], list[str], list[Issue]]:
    products: list[Product] = []
    categories: list[str] = []
    issues: list[Issue] = []

    def add_category(raw_category: Any, category_index: int, prefix: str) -> None:
        if not isinstance(raw_category, dict):
            issues.append(Issue("ERROR", "CATEGORY_TYPE", f"{prefix} must be an object"))
            return
        product_list = pick(raw_category, PRODUCT_LIST_KEYS)
        if not isinstance(product_list, list):
            issues.append(
                Issue("ERROR", "PRODUCT_LIST", f"{prefix} has no product list ({'/'.join(PRODUCT_LIST_KEYS)})")
            )
            return
        label = category_label(raw_category, category_index)
        categories.append(label)
        for product_index, raw_product in enumerate(product_list):
            location = f"{prefix}.{product_index}"
            product = product_from(raw_product, label, location)
            if product is None:
                issues.append(Issue("ERROR", "PRODUCT_TYPE", f"{location} must be an object"))
            else:
                products.append(product)

    if isinstance(data, dict):
        category_list = pick(data, CATEGORY_LIST_KEYS)
        if isinstance(category_list, list):
            for index, raw_category in enumerate(category_list):
                add_category(raw_category, index, f"categories[{index}]")
        else:
            product_list = pick(data, PRODUCT_LIST_KEYS)
            if isinstance(product_list, list):
                for index, raw_product in enumerate(product_list):
                    product = product_from(raw_product, "", f"products[{index}]")
                    if product is None:
                        issues.append(Issue("ERROR", "PRODUCT_TYPE", f"products[{index}] must be an object"))
                    else:
                        products.append(product)
            else:
                issues.append(Issue("ERROR", "MENU_SHAPE", "Top-level object has no category or product list"))
    elif isinstance(data, list):
        looks_categorized = any(
            isinstance(item, dict) and isinstance(pick(item, PRODUCT_LIST_KEYS), list)
            for item in data
        )
        if looks_categorized:
            for index, raw_category in enumerate(data):
                add_category(raw_category, index, f"categories[{index}]")
        else:
            for index, raw_product in enumerate(data):
                product = product_from(raw_product, "", f"products[{index}]")
                if product is None:
                    issues.append(Issue("ERROR", "PRODUCT_TYPE", f"products[{index}] must be an object"))
                else:
                    products.append(product)
    else:
        issues.append(Issue("ERROR", "MENU_SHAPE", "Top-level JSON must be an object or array"))

    if not categories:
        categories = list(
            dict.fromkeys(clean_text(product.category) for product in products if clean_text(product.category))
        )
    if not products:
        issues.append(Issue("ERROR", "EMPTY_MENU", "No products found"))
    return products, categories, issues


def price_problem(value: Any) -> str | None:
    if value is MISSING:
        return "price field is missing"
    if isinstance(value, bool):
        return "boolean is not a price"
    if isinstance(value, (int, float)):
        return None if value > 0 else "price must be greater than zero"
    if not isinstance(value, str) or not value.strip():
        return "price is empty"
    compact = value.strip().replace(" ", "")
    if compact.startswith("-"):
        return "price is negative"
    digits = re.sub(r"\D", "", compact)
    if not digits:
        return "price has no numeric value"
    if int(digits) == 0:
        return "price must be greater than zero"
    return None


def validate_products(products: list[Product]) -> tuple[list[Issue], dict[str, Any]]:
    issues: list[Issue] = []
    duplicate_keys: dict[tuple[str, str], list[str]] = {}
    image_owners: dict[str, list[str]] = {}
    missing_image_names: list[str] = []
    empty_description_count = 0

    for product in products:
        name = clean_text(product.name)
        category = clean_text(product.category)
        if product.name is MISSING or not name:
            issues.append(Issue("ERROR", "NAME", f"{product.location}: product name is missing/empty"))
        if product.category is MISSING or not category:
            issues.append(Issue("ERROR", "CATEGORY", f"{product.location}: category is missing/empty"))
        problem = price_problem(product.price)
        if problem:
            issues.append(Issue("ERROR", "PRICE", f"{product.location} ({name or '?' }): {problem}"))
        if product.description is MISSING or not clean_text(product.description):
            empty_description_count += 1

        if name and category:
            key = (normalized_name(category), normalized_name(name))
            duplicate_keys.setdefault(key, []).append(f"{category} / {name}")

        image = clean_text(product.image)
        if image:
            image_owners.setdefault(image, []).append(name or product.location)
        else:
            missing_image_names.append(name or product.location)

    duplicate_groups = [values for values in duplicate_keys.values() if len(values) > 1]
    for values in duplicate_groups:
        issues.append(Issue("ERROR", "DUPLICATE", "Duplicate category/name: " + " | ".join(values)))
    for image, owners in image_owners.items():
        if len(owners) > 1:
            issues.append(Issue("ERROR", "IMAGE_REUSE", f"Image '{image}' is shared by: {', '.join(owners)}"))

    return issues, {
        "duplicate_groups": duplicate_groups,
        "missing_image_names": missing_image_names,
        "empty_description_count": empty_description_count,
    }


def is_remote_reference(value: str) -> bool:
    return urlparse(value).scheme.lower() in {"http", "https", "data"} or value.startswith("//")


def media_files(image_dir: Path) -> list[Path]:
    if not image_dir.is_dir():
        return []
    return sorted(
        path for path in image_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in MEDIA_EXTENSIONS and not path.name.startswith(".")
    )


def resolve_local_image(root: Path, image_dir: Path, reference: str) -> Path | None:
    ref_path = Path(reference)
    if ref_path.is_absolute() or ".." in ref_path.parts:
        return None
    candidates = [root / ref_path, image_dir / ref_path]
    if ref_path.parts and ref_path.parts[0] == image_dir.name:
        candidates.insert(0, root / ref_path)
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    return None


def validate_images(root: Path, image_dir: Path, products: list[Product]) -> tuple[list[Issue], dict[str, Any]]:
    issues: list[Issue] = []
    disk_files = media_files(image_dir)
    disk_resolved = {path.resolve() for path in disk_files}
    matched: set[Path] = set()
    image_products = 0
    remote_count = 0

    for product in products:
        reference = clean_text(product.image)
        if not reference:
            continue
        image_products += 1
        name = clean_text(product.name) or product.location
        if is_remote_reference(reference):
            remote_count += 1
            issues.append(
                Issue("ERROR", "REMOTE_IMAGE", f"{name}: final image must be a local file, got {reference}")
            )
            continue
        resolved = resolve_local_image(root, image_dir, reference)
        if resolved is None:
            issues.append(Issue("ERROR", "MISSING_IMAGE", f"{name}: file not found for '{reference}'"))
            continue
        matched.add(resolved)
        if resolved.stat().st_size == 0:
            issues.append(Issue("ERROR", "EMPTY_IMAGE", f"{name}: image is 0 bytes ({reference})"))

    unreferenced = sorted(path for path in disk_resolved - matched)
    if unreferenced:
        preview = ", ".join(str(path.relative_to(image_dir.resolve())) for path in unreferenced[:10])
        suffix = " ..." if len(unreferenced) > 10 else ""
        issues.append(
            Issue("ERROR", "UNREFERENCED_IMAGE", f"{len(unreferenced)} image file(s) are not referenced: {preview}{suffix}")
        )
    if image_products != len(matched):
        issues.append(
            Issue(
                "ERROR",
                "IMAGE_COUNT",
                f"Products with image={image_products}, verified unique local files={len(matched)}",
            )
        )

    return issues, {
        "disk_files": len(disk_files),
        "image_products": image_products,
        "matched_images": len(matched),
        "remote_images": remote_count,
    }


def nonnegative_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def validate_differences(
    differences: Any,
    expected_total: int,
    location: str,
) -> list[Issue]:
    issues: list[Issue] = []
    if not isinstance(differences, list):
        return [Issue("ERROR", "COUNT_DIFF", f"{location}.differences must be an array")]
    total = 0
    for index, difference in enumerate(differences):
        item_location = f"{location}.differences[{index}]"
        if not isinstance(difference, dict):
            issues.append(Issue("ERROR", "COUNT_DIFF", f"{item_location} must be an object"))
            continue
        count = difference.get("count")
        reason = clean_text(difference.get("reason"))
        items = difference.get("items")
        if not nonnegative_int(count) or count == 0:
            issues.append(Issue("ERROR", "COUNT_DIFF", f"{item_location}.count must be a positive integer"))
            continue
        total += count
        if not reason:
            issues.append(Issue("ERROR", "COUNT_DIFF", f"{item_location}.reason is required"))
        if not isinstance(items, list) or len(items) != count or any(not clean_text(item) for item in items):
            issues.append(
                Issue("ERROR", "COUNT_DIFF", f"{item_location}.items must name exactly {count} item(s)")
            )
    if total != expected_total:
        issues.append(
            Issue(
                "ERROR",
                "COUNT_DIFF",
                f"{location}: explained difference={total}, arithmetic difference={expected_total}",
            )
        )
    return issues


def validate_counts(path: Path, actual_count: int, actual_categories: list[str]) -> tuple[list[Issue], dict[str, Any]]:
    issues: list[Issue] = []
    summary = {"sources": 0, "input_count": None, "expected_final": None}
    if not path.is_file():
        return [Issue("ERROR", "COUNT_FILE", f"Count evidence is missing: {path}")], summary
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [Issue("ERROR", "COUNT_FILE", f"Cannot read {path}: {exc}")], summary
    if not isinstance(data, dict):
        return [Issue("ERROR", "COUNT_FILE", "ham/sayim.json must be an object")], summary

    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        issues.append(Issue("ERROR", "COUNT_SOURCE", "sources must be a non-empty array"))
    else:
        summary["sources"] = len(sources)
        for index, source in enumerate(sources):
            location = f"sources[{index}]"
            if not isinstance(source, dict):
                issues.append(Issue("ERROR", "COUNT_SOURCE", f"{location} must be an object"))
                continue
            if not clean_text(source.get("name")):
                issues.append(Issue("ERROR", "COUNT_SOURCE", f"{location}.name is required"))
            if not clean_text(source.get("method")):
                issues.append(Issue("ERROR", "COUNT_SOURCE", f"{location}.method is required"))
            observed = source.get("observed_count")
            raw = source.get("raw_count")
            if not nonnegative_int(observed) or not nonnegative_int(raw):
                issues.append(
                    Issue("ERROR", "COUNT_SOURCE", f"{location} observed_count/raw_count must be non-negative integers")
                )
                continue
            issues.extend(validate_differences(source.get("differences", []), abs(observed - raw), location))

    reconciliation = data.get("reconciliation")
    if not isinstance(reconciliation, dict):
        issues.append(Issue("ERROR", "RECONCILIATION", "reconciliation object is required"))
    else:
        input_count = reconciliation.get("input_count")
        final_count = reconciliation.get("final_count")
        summary["input_count"] = input_count
        summary["expected_final"] = final_count
        if not nonnegative_int(input_count) or not nonnegative_int(final_count):
            issues.append(
                Issue("ERROR", "RECONCILIATION", "reconciliation input_count/final_count must be non-negative integers")
            )
        else:
            issues.extend(
                validate_differences(
                    reconciliation.get("differences", []),
                    abs(input_count - final_count),
                    "reconciliation",
                )
            )
            if final_count != actual_count:
                issues.append(
                    Issue("ERROR", "FINAL_COUNT", f"sayim.json final_count={final_count}, menu.json products={actual_count}")
                )

    expected_order = data.get("category_order")
    if not isinstance(expected_order, list) or not expected_order or any(not clean_text(item) for item in expected_order):
        issues.append(Issue("ERROR", "CATEGORY_ORDER", "category_order must be a non-empty string array"))
    elif expected_order != actual_categories:
        issues.append(
            Issue(
                "ERROR",
                "CATEGORY_ORDER",
                f"Expected {expected_order}, menu.json has {actual_categories}",
            )
        )
    return issues, summary


def check_supporting_files(root: Path, counts_path: Path) -> list[Issue]:
    issues: list[Issue] = []
    menu_txt = root / "menu.txt"
    if not menu_txt.is_file() or menu_txt.stat().st_size == 0:
        issues.append(Issue("ERROR", "MENU_TXT", f"Readable menu output is missing/empty: {menu_txt}"))
    raw_dir = counts_path.parent
    raw_files = [path for path in raw_dir.rglob("*") if path.is_file() and path != counts_path]
    if not raw_files:
        issues.append(Issue("ERROR", "RAW_EVIDENCE", f"No reproducible raw evidence beside {counts_path.name} in {raw_dir}"))
    return issues


def format_report(
    root: Path,
    menu_path: Path,
    counts_path: Path,
    image_dir: Path,
    products: list[Product],
    categories: list[str],
    issues: list[Issue],
    product_summary: dict[str, Any],
    image_summary: dict[str, Any],
    count_summary: dict[str, Any],
) -> str:
    errors = [issue for issue in issues if issue.severity == "ERROR"]
    warnings = [issue for issue in issues if issue.severity == "WARN"]
    counts = Counter(clean_text(product.category) or "<missing>" for product in products)
    lines = [
        "MENU SCRAPE ACCEPTANCE REPORT",
        f"STATUS: {'FAIL' if errors else 'PASS'}",
        f"ROOT: {root}",
        f"MENU: {menu_path}",
        f"COUNTS: {counts_path}",
        f"IMAGES: {image_dir}",
        "",
        "SUMMARY",
        f"- products: {len(products)}",
        f"- categories: {len(categories)}",
        f"- sources recorded: {count_summary['sources']}",
        f"- reconciliation input/final: {count_summary['input_count']}/{count_summary['expected_final']}",
        f"- products with image: {image_summary['image_products']}",
        f"- verified local images: {image_summary['matched_images']}",
        f"- image files on disk: {image_summary['disk_files']}",
        f"- products without image: {len(product_summary['missing_image_names'])}",
        f"- products without description: {product_summary['empty_description_count']}",
        f"- errors/warnings: {len(errors)}/{len(warnings)}",
        "",
        "CATEGORY COUNTS",
    ]
    lines.extend(f"- {category}: {count}" for category, count in counts.items())
    if product_summary["missing_image_names"]:
        lines.extend(["", "PRODUCTS WITHOUT IMAGE"])
        lines.extend(f"- {name}" for name in product_summary["missing_image_names"])
    lines.extend(["", "FINDINGS"])
    if not issues:
        lines.append("- none")
    else:
        lines.extend(f"- [{issue.severity}] {issue.code}: {issue.message}" for issue in issues)
    lines.extend(["", "The validator did not modify menu data or images.", ""])
    return "\n".join(lines)


def resolve_option(root: Path, value: str | None, default: Path) -> Path:
    if value is None:
        return default
    path = Path(value).expanduser()
    return path if path.is_absolute() else root / path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate menu scrape acceptance evidence without fixing data")
    parser.add_argument("root", nargs="?", default=".", help="menu_scrape directory or menu.json path")
    parser.add_argument("--menu", help="menu JSON path, relative to root")
    parser.add_argument("--images", help="product image directory, relative to root")
    parser.add_argument("--counts", help="count evidence JSON, relative to root")
    parser.add_argument("--report", help="report path, relative to root")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    supplied_root = Path(args.root).expanduser().resolve()
    if supplied_root.is_file():
        root = supplied_root.parent
        default_menu = supplied_root
    else:
        root = supplied_root
        default_menu = root / "menu.json"
    menu_path = resolve_option(root, args.menu, default_menu)
    image_dir = resolve_option(root, args.images, root / "gorseller")
    counts_path = resolve_option(root, args.counts, root / "ham" / "sayim.json")
    report_path = resolve_option(root, args.report, root / "dogrulama-raporu.txt")

    issues: list[Issue] = []
    data: Any = None
    if not menu_path.is_file():
        issues.append(Issue("ERROR", "MENU_FILE", f"Menu JSON is missing: {menu_path}"))
    else:
        try:
            data = json.loads(menu_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            issues.append(Issue("ERROR", "MENU_FILE", f"Cannot read {menu_path}: {exc}"))

    products: list[Product] = []
    categories: list[str] = []
    if data is not None:
        products, categories, shape_issues = flatten_menu(data)
        issues.extend(shape_issues)

    product_issues, product_summary = validate_products(products)
    image_issues, image_summary = validate_images(root, image_dir, products)
    count_issues, count_summary = validate_counts(counts_path, len(products), categories)
    issues.extend(product_issues)
    issues.extend(image_issues)
    issues.extend(count_issues)
    issues.extend(check_supporting_files(root, counts_path))

    report = format_report(
        root,
        menu_path,
        counts_path,
        image_dir,
        products,
        categories,
        issues,
        product_summary,
        image_summary,
        count_summary,
    )
    try:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report, encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: cannot write report {report_path}: {exc}", file=sys.stderr)
        return 2

    error_count = sum(issue.severity == "ERROR" for issue in issues)
    print(f"{'FAIL' if error_count else 'PASS'}: {len(products)} products, {error_count} error(s)")
    print(f"Report: {report_path}")
    return 1 if error_count else 0


if __name__ == "__main__":
    raise SystemExit(main())
