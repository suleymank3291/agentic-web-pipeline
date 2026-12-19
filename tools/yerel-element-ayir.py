#!/usr/bin/env python3
"""MobileSAM ile kaynak pikselleri koruyan yerel ve toplu element ayırma.

Manifest örneği:
{
  "media_root": "/mutlak/veya/manifest/goreli/medya",
  "files": [
    {
      "source": "afis.jpg",
      "targets": [
        {
          "name": "sol-bardak-el-kol",
          "box": [0, 292, 258, 715],
          "anchor": [170, 385],
          "negative_points": [[210, 620], [285, 455]],
          "fill_holes": true,
          "padding": 10
        }
      ]
    }
  ]
}

Koordinatlar kaynak görsel piksel uzayındadır. ``box``: sol, üst, sağ, alt.
``anchor`` tutulacak bağlı parçanın içindeki bir noktadır. Pozitif/negatif noktalar
yalnız komşu nesne bulaşan zor vakalarda gerekir.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.request
import warnings
from datetime import datetime
from pathlib import Path
from typing import Any

PROGRAM_STARTED = time.perf_counter()
TOOL_VERSION = "1.0.0"
MOBILE_SAM_COMMIT = "f706ad9c4eb7f219c00d9050e46328518ffb65d2"
MODEL_URL = (
    "https://raw.githubusercontent.com/ChaoningZhang/MobileSAM/master/"
    "weights/mobile_sam.pt"
)
MODEL_SHA256 = "6dbb90523a35330fedd7f1d3dfc66f995213d81b29a5ca8108dbcdd4e37d6c2f"
CACHE_ROOT = (
    Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    / "ccode-tools"
    / "yerel-element-ayir"
)
VENV_DIR = CACHE_ROOT / "venv"
VENV_PYTHON = VENV_DIR / "bin" / "python"
CHECKPOINT = CACHE_ROOT / "mobile_sam.pt"


class ToolError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_checked(command: list[str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, check=True)


def setup_runtime() -> None:
    """Araç bağımlılıklarını kullanıcı cache'inde, sistem Python'ından ayrı kur."""
    CACHE_ROOT.mkdir(parents=True, exist_ok=True)
    uv = shutil.which("uv")
    if not uv:
        raise ToolError(
            "`uv` bulunamadı. Önce uv kurun: https://docs.astral.sh/uv/"
        )

    if not VENV_PYTHON.exists():
        run_checked([uv, "venv", "--python", "3.12", str(VENV_DIR)])
        run_checked(
            [
                uv,
                "pip",
                "install",
                "--python",
                str(VENV_PYTHON),
                "torch",
                "torchvision",
                "--index-url",
                "https://download.pytorch.org/whl/cpu",
            ]
        )
        run_checked(
            [
                uv,
                "pip",
                "install",
                "--python",
                str(VENV_PYTHON),
                "--no-deps",
                (
                    "git+https://github.com/ChaoningZhang/MobileSAM.git@"
                    f"{MOBILE_SAM_COMMIT}"
                ),
            ]
        )
        run_checked(
            [
                uv,
                "pip",
                "install",
                "--python",
                str(VENV_PYTHON),
                "timm==1.0.28",
                "opencv-python-headless",
                "pillow",
            ]
        )

    checkpoint_valid = (
        CHECKPOINT.exists() and sha256_file(CHECKPOINT) == MODEL_SHA256
    )
    if not checkpoint_valid:
        temporary = CACHE_ROOT / "mobile_sam.pt.part"
        if temporary.exists():
            temporary.unlink()
        print(f"Model indiriliyor: {MODEL_URL}", flush=True)
        urllib.request.urlretrieve(MODEL_URL, temporary)
        actual = sha256_file(temporary)
        if actual != MODEL_SHA256:
            temporary.unlink(missing_ok=True)
            raise ToolError(
                f"Model checksum uyuşmadı: beklenen {MODEL_SHA256}, gelen {actual}"
            )
        temporary.replace(CHECKPOINT)

    print(
        json.dumps(
            {
                "status": "hazir",
                "runtime": str(VENV_DIR),
                "checkpoint": str(CHECKPOINT),
                "checkpoint_sha256": MODEL_SHA256,
                "system_python_untouched": True,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


def bootstrap_main() -> int:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--setup", action="store_true")
    parser.add_argument("--worker", action="store_true")
    known, _ = parser.parse_known_args()
    if known.worker:
        return worker_main()
    if known.setup:
        setup_runtime()
        return 0
    if (
        not VENV_PYTHON.exists()
        or not CHECKPOINT.exists()
        or sha256_file(CHECKPOINT) != MODEL_SHA256
    ):
        print("İlk kullanım: izole yerel çalışma ortamı hazırlanıyor.", flush=True)
        setup_runtime()
    os.execv(
        str(VENV_PYTHON),
        [str(VENV_PYTHON), str(Path(__file__).resolve()), "--worker", *sys.argv[1:]],
    )
    return 0


def load_manifest(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ToolError(f"Manifest okunamadı: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("files"), list):
        raise ToolError("Manifest kökünde `files` listesi olmalı.")
    return data


def resolve_media_root(manifest: dict[str, Any], manifest_path: Path) -> Path:
    raw = manifest.get("media_root", ".")
    root = Path(raw)
    if not root.is_absolute():
        root = manifest_path.parent / root
    return root.resolve()


def validate_manifest(
    manifest: dict[str, Any], manifest_path: Path
) -> tuple[Path, list[dict[str, Any]]]:
    from PIL import Image

    media_root = resolve_media_root(manifest, manifest_path)
    validated: list[dict[str, Any]] = []
    names_seen: set[tuple[str, str]] = set()
    for file_index, file_spec in enumerate(manifest["files"]):
        if not isinstance(file_spec, dict) or not file_spec.get("source"):
            raise ToolError(f"files[{file_index}].source eksik.")
        source = Path(file_spec["source"])
        if not source.is_absolute():
            source = media_root / source
        source = source.resolve()
        if not source.is_file():
            raise ToolError(f"Kaynak bulunamadı: {source}")
        try:
            with Image.open(source) as opened:
                width, height = opened.size
        except OSError as exc:
            raise ToolError(f"Görsel okunamadı: {source}: {exc}") from exc
        targets = file_spec.get("targets")
        if not isinstance(targets, list) or not targets:
            raise ToolError(f"{source.name}: targets boş.")
        clean_targets = []
        for target_index, target in enumerate(targets):
            prefix = f"{source.name}: targets[{target_index}]"
            if not isinstance(target, dict) or not target.get("name"):
                raise ToolError(f"{prefix}.name eksik.")
            name = slugify(str(target["name"]))
            if not name:
                raise ToolError(f"{prefix}.name dosya adına dönüşemedi.")
            identity = (str(source), name)
            if identity in names_seen:
                raise ToolError(f"Aynı kaynakta yinelenen hedef adı: {name}")
            names_seen.add(identity)
            box = validate_point_list(target.get("box"), 4, f"{prefix}.box")
            left, top, right, bottom = box
            if not (0 <= left < right <= width and 0 <= top < bottom <= height):
                raise ToolError(
                    f"{prefix}.box görsel dışında; boyut {width}x{height}, box {box}"
                )
            anchor = validate_point_list(
                target.get("anchor"), 2, f"{prefix}.anchor"
            )
            if not (0 <= anchor[0] < width and 0 <= anchor[1] < height):
                raise ToolError(f"{prefix}.anchor görsel dışında: {anchor}")
            positive = validate_points(
                target.get("positive_points", []), f"{prefix}.positive_points"
            )
            negative = validate_points(
                target.get("negative_points", []), f"{prefix}.negative_points"
            )
            for point in [*positive, *negative]:
                if not (0 <= point[0] < width and 0 <= point[1] < height):
                    raise ToolError(f"{prefix}: nokta görsel dışında: {point}")
            clean_targets.append(
                {
                    "name": name,
                    "box": box,
                    "anchor": anchor,
                    "positive_points": positive,
                    "negative_points": negative,
                    "fill_holes": bool(target.get("fill_holes", True)),
                    "padding": max(0, int(target.get("padding", 10))),
                    "feather": max(0.0, float(target.get("feather", 0.6))),
                }
            )
        validated.append(
            {
                "source": source,
                "size": [width, height],
                "targets": clean_targets,
            }
        )
    return media_root, validated


def validate_point_list(value: Any, length: int, label: str) -> list[int]:
    if (
        not isinstance(value, list)
        or len(value) != length
        or not all(isinstance(item, (int, float)) for item in value)
    ):
        raise ToolError(f"{label}, {length} sayılık liste olmalı.")
    return [int(round(item)) for item in value]


def validate_points(value: Any, label: str) -> list[list[int]]:
    if not isinstance(value, list):
        raise ToolError(f"{label} liste olmalı.")
    return [
        validate_point_list(point, 2, f"{label}[{index}]")
        for index, point in enumerate(value)
    ]


def slugify(value: str) -> str:
    import re
    import unicodedata

    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", ascii_value).strip("-")


def read_rgb(path: Path) -> Any:
    import cv2
    import numpy as np

    bgr = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if bgr is None:
        raise ToolError(f"Görsel decode edilemedi: {path}")
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def component_at(mask: Any, point: list[int]) -> Any:
    import cv2
    import numpy as np

    count, labels, stats, _ = cv2.connectedComponentsWithStats(
        mask.astype(np.uint8), connectivity=8
    )
    if count <= 1:
        raise ToolError("Model boş maske döndürdü.")
    x, y = point
    selected = int(labels[y, x])
    if selected == 0:
        selected = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return labels == selected


def fill_enclosed_holes(mask: Any) -> Any:
    import cv2
    import numpy as np

    binary = mask.astype(np.uint8)
    padded = cv2.copyMakeBorder(binary, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    inverse = (1 - padded) * 255
    flood = inverse.copy()
    flood_mask = np.zeros((flood.shape[0] + 2, flood.shape[1] + 2), dtype=np.uint8)
    cv2.floodFill(flood, flood_mask, (0, 0), 128)
    enclosed = flood == 255
    return (padded.astype(bool) | enclosed)[1:-1, 1:-1]


def feather_alpha(mask: Any, sigma: float) -> Any:
    import cv2
    import numpy as np

    raw = mask.astype(np.uint8) * 255
    if sigma <= 0:
        return raw
    alpha = cv2.GaussianBlur(raw, (3, 3), sigma)
    alpha[alpha < 5] = 0
    alpha[alpha > 250] = 255
    return alpha


def save_cutout(
    source: Any,
    mask: Any,
    target: dict[str, Any],
    case_dir: Path,
    score: float,
    source_path: Path,
) -> dict[str, Any]:
    import numpy as np
    from PIL import Image

    clean = component_at(mask, target["anchor"])
    if target["fill_holes"]:
        clean = fill_enclosed_holes(clean)
    alpha = feather_alpha(clean, target["feather"])
    ys, xs = np.nonzero(alpha)
    if len(xs) == 0:
        raise ToolError(f"{source_path.name}/{target['name']}: maske boş.")
    padding = target["padding"]
    left = max(0, int(xs.min()) - padding)
    right = min(source.shape[1], int(xs.max()) + 1 + padding)
    top = max(0, int(ys.min()) - padding)
    bottom = min(source.shape[0], int(ys.max()) + 1 + padding)
    rgba = np.dstack([source, alpha])
    crop = rgba[top:bottom, left:right]
    output = case_dir / f"{target['name']}.png"
    Image.fromarray(crop).save(output, optimize=True)

    opaque = alpha == 255
    source_identity = bool(
        opaque.any() and np.array_equal(rgba[:, :, :3][opaque], source[opaque])
    )
    coverage = float(clean.mean())
    review_reasons = []
    if score < 0.90:
        review_reasons.append("dusuk_sam_skoru")
    if coverage > 0.65:
        review_reasons.append("maske_gorselin_cogunu_kapliyor")
    if not source_identity:
        review_reasons.append("kaynak_piksel_kimligi_bozuk")
    return {
        "name": target["name"],
        "output": str(output),
        "sam_score": round(score, 6),
        "crop": [left, top, right, bottom],
        "size": [right - left, bottom - top],
        "mask_coverage": round(coverage, 6),
        "touches_source_edge": {
            "left": left == 0,
            "top": top == 0,
            "right": right == source.shape[1],
            "bottom": bottom == source.shape[0],
        },
        "alpha_min": int(alpha.min()),
        "alpha_max": int(alpha.max()),
        "rgb_source_identical": source_identity,
        "status": "incele" if review_reasons else "tamam",
        "review_reasons": review_reasons,
    }


def make_contact_sheet(entries: list[dict[str, Any]], output: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    cell_w, cell_h, label_h = 300, 340, 38
    sheet = Image.new("RGB", (cell_w * len(entries), cell_h * 3), "#111827")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for column, entry in enumerate(entries):
        with Image.open(entry["output"]) as opened:
            cutout = opened.convert("RGBA")
        for row, (label, color) in enumerate(
            (("checker", None), ("white", "#ffffff"), ("black", "#080808"))
        ):
            canvas = (
                checker_background((cell_w, cell_h - label_h))
                if color is None
                else Image.new("RGB", (cell_w, cell_h - label_h), color)
            )
            preview = cutout.copy()
            preview.thumbnail((cell_w - 20, cell_h - label_h - 20))
            canvas.paste(
                preview,
                (
                    (cell_w - preview.width) // 2,
                    (cell_h - label_h - preview.height) // 2,
                ),
                preview,
            )
            x, y = column * cell_w, row * cell_h
            sheet.paste(canvas, (x, y))
            draw.text(
                (x + 6, y + cell_h - label_h + 9),
                f"{entry['name']} | {label} | {entry['status']}",
                fill="#ffffff",
                font=font,
            )
    sheet.save(output, quality=94)


def checker_background(size: tuple[int, int], tile: int = 12) -> Any:
    from PIL import Image, ImageDraw

    canvas = Image.new("RGB", size, "#e5e7eb")
    draw = ImageDraw.Draw(canvas)
    for y in range(0, size[1], tile):
        for x in range(0, size[0], tile):
            if (x // tile + y // tile) % 2:
                draw.rectangle((x, y, x + tile, y + tile), fill="#a3a3a3")
    return canvas


def default_output(manifest_path: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return manifest_path.parent / f"{manifest_path.stem}_elementler-{stamp}"


def process(
    manifest_path: Path,
    output: Path,
    dry_run: bool,
) -> dict[str, Any]:
    manifest = load_manifest(manifest_path)
    _, files = validate_manifest(manifest, manifest_path)
    plan = {
        "manifest": str(manifest_path),
        "output": str(output),
        "source_count": len(files),
        "target_count": sum(len(item["targets"]) for item in files),
        "sources": [
            {
                "source": str(item["source"]),
                "size": item["size"],
                "targets": item["targets"],
            }
            for item in files
        ],
    }
    if dry_run:
        return {"status": "dry-run", **plan}
    if output.exists():
        raise ToolError(f"Çıktı klasörü zaten var, üzerine yazılmadı: {output}")
    output.mkdir(parents=True)

    warnings.filterwarnings("ignore")
    import numpy as np
    import torch
    from mobile_sam import SamPredictor, sam_model_registry

    started = time.perf_counter()
    model = sam_model_registry["vit_t"](checkpoint=str(CHECKPOINT))
    model.eval()
    predictor = SamPredictor(model)
    model_load_seconds = time.perf_counter() - started
    all_entries: list[dict[str, Any]] = []
    case_reports = []

    for file_spec in files:
        source_path: Path = file_spec["source"]
        source = read_rgb(source_path)
        case_dir = output / slugify(source_path.stem)
        case_dir.mkdir()
        embedding_started = time.perf_counter()
        predictor.set_image(source)
        embedding_seconds = time.perf_counter() - embedding_started
        target_started = time.perf_counter()
        case_entries = []
        for target in file_spec["targets"]:
            box = np.asarray(target["box"], dtype=np.float32)
            masks, scores, logits = predictor.predict(
                box=box, multimask_output=True
            )
            selected = int(np.argmax(scores))
            mask = masks[selected]
            score = float(scores[selected])
            points = target["positive_points"] + target["negative_points"]
            if points:
                labels = [1] * len(target["positive_points"]) + [0] * len(
                    target["negative_points"]
                )
                refined, refined_scores, _ = predictor.predict(
                    point_coords=np.asarray(points, dtype=np.float32),
                    point_labels=np.asarray(labels, dtype=np.int32),
                    box=box,
                    mask_input=logits[selected][None, :, :],
                    multimask_output=True,
                )
                selected = int(np.argmax(refined_scores))
                mask = refined[selected]
                score = float(refined_scores[selected])
            entry = save_cutout(
                source, mask, target, case_dir, score, source_path
            )
            case_entries.append(entry)
            all_entries.append(entry)
        case_reports.append(
            {
                "source": str(source_path),
                "size": file_spec["size"],
                "embedding_seconds": round(embedding_seconds, 4),
                "targets_seconds": round(
                    time.perf_counter() - target_started, 4
                ),
                "entries": case_entries,
            }
        )

    qa_path = output / "_qa-3-zemin.jpg"
    make_contact_sheet(all_entries, qa_path)
    report = {
        "tool": "yerel-element-ayir",
        "tool_version": TOOL_VERSION,
        "engine": "MobileSAM vit_t CPU",
        "mobile_sam_commit": MOBILE_SAM_COMMIT,
        "checkpoint_sha256": MODEL_SHA256,
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "torch": torch.__version__,
        "manifest": str(manifest_path),
        "output": str(output),
        "source_count": len(files),
        "target_count": len(all_entries),
        "model_load_seconds": round(model_load_seconds, 4),
        "processing_wall_seconds": round(time.perf_counter() - started, 4),
        "command_wall_seconds": round(time.perf_counter() - PROGRAM_STARTED, 4),
        "all_source_pixels_identical": all(
            item["rgb_source_identical"] for item in all_entries
        ),
        "needs_review_count": sum(
            item["status"] != "tamam" for item in all_entries
        ),
        "qa_contact_sheet": str(qa_path),
        "cases": case_reports,
    }
    report_path = output / "_element_raporu.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report


def worker_main() -> int:
    parser = argparse.ArgumentParser(
        description="MobileSAM ile kaynak RGB'yi koruyarak şeffaf element çıkar."
    )
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument(
        "--dry-run", action="store_true", help="Manifesti doğrula; model çalıştırma."
    )
    args = parser.parse_args()
    manifest_path = args.manifest.expanduser().resolve()
    output = (
        args.out.expanduser().resolve()
        if args.out
        else default_output(manifest_path).resolve()
    )
    report = process(manifest_path, output, args.dry_run)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(bootstrap_main())
    except (ToolError, subprocess.CalledProcessError, OSError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        raise SystemExit(2)
