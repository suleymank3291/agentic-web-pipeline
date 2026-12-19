#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "fal-client>=0.11.0",
#   "Pillow>=10.0.0",
#   "requests>=2.31.0",
# ]
# ///
"""
toplu-element-ayir.py — Sosyal medya görsellerinden toplu şeffaf element çıkarma.

Bir medya klasöründeki her görseli yalnız bir kez fal CDN'e yükler, istenen nesneler
için SAM 3 segmentasyonu çalıştırır ve sonuçları kırpılmış RGBA PNG olarak indirir.
Canva/ChatGPT arayüzünde tek tek yükleme-indirme döngüsünün yerini almak içindir.

Kurulum:
    uv run toplu-element-ayir.py --help
    # FAL_KEY ortam değişkeni veya ~/.config/ccode/fal-key gerekir.

En basit kullanım:
    python3 toplu-element-ayir.py ./medya \
      --prompt "hamburger" --prompt "french fries"

Dosyaya özel istekler:
    python3 toplu-element-ayir.py ./medya --manifest elementler.json

Manifest:
    {
      "global_prompts": ["hamburger"],
      "files": {
        "masa-1.jpg": ["french fries", "drink"],
        "alt/masa-2.png": ["person"]
      }
    }

Güvenlik:
  - Kaynak görsellere asla yazmaz.
  - Her çalışma için yeni, zaman damgalı bir çıktı klasörü açar.
  - Boş/aşırı geniş maskeleri teslim etmek yerine inceleme raporuna yollar.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
import time
import unicodedata
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import requests
from PIL import Image, ImageDraw, ImageFont, ImageOps

MODEL_ID = "fal-ai/sam-3/image"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
DEFAULT_MAX_MASKS = 8
DEFAULT_WORKERS = 4
DEFAULT_KEY_FILE = Path.home() / ".config" / "ccode" / "fal-key"
MIN_COVERAGE = 0.001
MAX_COVERAGE = 0.95


@dataclass(frozen=True)
class Job:
    source: Path
    relative_source: str
    prompt: str


@dataclass
class OutputEntry:
    source: str
    prompt: str
    status: str
    output: str | None = None
    mask_index: int | None = None
    score: float | None = None
    box: Any = None
    alpha_coverage: float | None = None
    size: list[int] | None = None
    reason: str | None = None


def slug(value: str, fallback: str = "element") -> str:
    value = value.translate(str.maketrans({"ı": "i", "İ": "I", "ş": "s", "Ş": "S"}))
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii").lower()
    clean = re.sub(r"[^a-z0-9]+", "-", ascii_value).strip("-")
    return clean or fallback


def discover_images(root: Path, recursive: bool = False) -> list[Path]:
    iterator: Iterable[Path] = root.rglob("*") if recursive else root.iterdir()
    return sorted(
        (
            path
            for path in iterator
            if path.is_file()
            and path.suffix.lower() in IMAGE_EXTENSIONS
            and not any(part.startswith("_elementler") for part in path.parts)
        ),
        key=lambda item: item.as_posix().casefold(),
    )


def load_manifest(path: Path | None) -> dict[str, Any]:
    if path is None:
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Manifest okunamadı: {exc}") from exc
    if not isinstance(data, dict):
        raise TypeError("Manifest kökü JSON nesnesi olmalı.")
    return data


def _prompt_list(value: Any, field: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValueError(f"{field} bir metin listesi olmalı.")
    return [item.strip() for item in value if item.strip()]


def build_jobs(
    root: Path,
    images: list[Path],
    cli_prompts: list[str],
    manifest: dict[str, Any],
) -> list[Job]:
    globals_from_manifest = _prompt_list(
        manifest.get("global_prompts"), "global_prompts"
    )
    file_prompts = manifest.get("files", {})
    if not isinstance(file_prompts, dict):
        raise TypeError("Manifest içindeki files bir nesne olmalı.")

    known = {path.relative_to(root).as_posix(): path for path in images}
    unknown = sorted(set(file_prompts) - set(known))
    if unknown:
        raise ValueError(
            "Manifestte klasörde bulunmayan dosya var: " + ", ".join(unknown)
        )

    jobs: list[Job] = []
    base_prompts = [prompt.strip() for prompt in cli_prompts if prompt.strip()]
    base_prompts.extend(globals_from_manifest)

    for relative, image in known.items():
        prompts = list(base_prompts)
        prompts.extend(_prompt_list(file_prompts.get(relative), f"files.{relative}"))
        unique_prompts = list(dict.fromkeys(prompts))
        for prompt in unique_prompts:
            jobs.append(Job(image, relative, prompt))
    return jobs


def create_run_dir(root: Path, requested_out: Path | None) -> Path:
    base = requested_out or root.parent / f"{root.name}_elementler"
    stamp = datetime.now().astimezone().strftime("run-%Y%m%d-%H%M%S")
    candidate = base / stamp
    serial = 2
    while candidate.exists():
        candidate = base / f"{stamp}-{serial}"
        serial += 1
    candidate.mkdir(parents=True)
    return candidate


def _image_url(value: Any) -> str | None:
    if isinstance(value, str):
        return value
    if not isinstance(value, dict):
        return None
    for key in ("url", "image_url"):
        if isinstance(value.get(key), str):
            return value[key]
    image = value.get("image")
    if isinstance(image, str):
        return image
    if isinstance(image, dict):
        return _image_url(image)
    return None


def extract_result_arrays(
    result: dict[str, Any],
) -> tuple[list[str], list[Any], list[Any]]:
    raw_masks = result.get("masks", [])
    if not isinstance(raw_masks, list):
        raw_masks = [raw_masks]
    urls = [url for item in raw_masks if (url := _image_url(item))]

    scores = result.get("scores", [])
    boxes = result.get("boxes", [])
    if not isinstance(scores, list):
        scores = []
    if not isinstance(boxes, list):
        boxes = []
    metadata = result.get("metadata", [])
    if isinstance(metadata, list):
        if not scores:
            scores = [
                item.get("score") if isinstance(item, dict) else None
                for item in metadata
            ]
        if not boxes:
            boxes = [
                item.get("box") if isinstance(item, dict) else None for item in metadata
            ]
    return urls, scores, boxes


def load_fal_key(key_file: Path) -> bool:
    if os.environ.get("FAL_KEY"):
        return True
    try:
        key = key_file.expanduser().read_text(encoding="utf-8").strip()
    except OSError:
        return False
    if not key:
        return False
    os.environ["FAL_KEY"] = key
    return True


def download_bytes(url: str, timeout: int = 90) -> bytes:
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response.content


def mask_to_alpha(mask_image: Image.Image, target_size: tuple[int, int]) -> Image.Image:
    """SAM maskesini 0..255 alpha kanalına çevirir.

    Transparan sonuçta gerçek alpha kanalını, binary/RGB maskede parlaklığı kullanır.
    Beyaz arka planlı ters maskeyi kenar çoğunluğuna bakarak otomatik çevirir.
    """
    rgba = mask_image.convert("RGBA")
    alpha = rgba.getchannel("A")
    alpha_min, alpha_max = alpha.getextrema()
    if alpha_min < 250 and alpha_max > alpha_min:
        mask = alpha
    else:
        mask = ImageOps.grayscale(mask_image.convert("RGB"))

    if mask.size != target_size:
        mask = mask.resize(target_size, Image.Resampling.NEAREST)

    # Kenarların çoğu beyazsa maske büyük olasılıkla ters verilmiştir.
    width, height = mask.size
    border = list(mask.crop((0, 0, width, 1)).getdata())
    border += list(mask.crop((0, height - 1, width, height)).getdata())
    border += list(mask.crop((0, 0, 1, height)).getdata())
    border += list(mask.crop((width - 1, 0, width, height)).getdata())
    if border and sum(pixel >= 128 for pixel in border) / len(border) > 0.6:
        mask = ImageOps.invert(mask)

    return mask.point(lambda pixel: 255 if pixel >= 128 else 0, mode="L")


def render_cutout(
    source_image: Image.Image,
    mask_image: Image.Image,
    padding: int,
) -> tuple[Image.Image | None, float, str | None]:
    source = ImageOps.exif_transpose(source_image).convert("RGBA")
    alpha = mask_to_alpha(mask_image, source.size)
    histogram = alpha.histogram()
    foreground = sum(histogram[128:])
    coverage = foreground / max(1, source.width * source.height)

    if coverage < MIN_COVERAGE:
        return None, coverage, "maske boş veya çok küçük"
    if coverage > MAX_COVERAGE:
        return None, coverage, "maske neredeyse tüm görseli kaplıyor"

    bbox = alpha.getbbox()
    if bbox is None:
        return None, coverage, "maske için sınır kutusu bulunamadı"

    left = max(0, bbox[0] - padding)
    top = max(0, bbox[1] - padding)
    right = min(source.width, bbox[2] + padding)
    bottom = min(source.height, bbox[3] + padding)
    source.putalpha(alpha)
    return source.crop((left, top, right, bottom)), coverage, None


def _score_at(scores: list[Any], index: int) -> float | None:
    if index >= len(scores):
        return None
    value = scores[index]
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, dict):
        for key in ("score", "confidence"):
            if isinstance(value.get(key), (int, float)):
                return float(value[key])
    return None


def _box_at(boxes: list[Any], index: int) -> Any:
    return boxes[index] if index < len(boxes) else None


def unique_output_path(
    run_dir: Path, source: str, prompt: str, mask_index: int
) -> Path:
    relative = Path(source)
    source_slug = slug(relative.with_suffix("").as_posix(), "gorsel")
    stem = f"{source_slug}__{slug(prompt)}__{mask_index + 1:02d}.png"
    path = run_dir / stem
    serial = 2
    while path.exists():
        path = run_dir / f"{Path(stem).stem}-{serial}.png"
        serial += 1
    return path


def process_result(
    job: Job,
    result: dict[str, Any],
    run_dir: Path,
    padding: int,
    min_score: float,
) -> list[OutputEntry]:
    urls, scores, boxes = extract_result_arrays(result)
    if not urls:
        return [
            OutputEntry(
                source=job.relative_source,
                prompt=job.prompt,
                status="inceleme",
                reason="SAM 3 maske döndürmedi",
            )
        ]

    with Image.open(job.source) as opened:
        source = opened.copy()

    entries: list[OutputEntry] = []
    for index, url in enumerate(urls):
        score = _score_at(scores, index)
        if score is not None and score < min_score:
            entries.append(
                OutputEntry(
                    source=job.relative_source,
                    prompt=job.prompt,
                    status="inceleme",
                    mask_index=index,
                    score=score,
                    box=_box_at(boxes, index),
                    reason=f"skor eşik altında ({score:.3f} < {min_score:.3f})",
                )
            )
            continue

        try:
            with Image.open(io.BytesIO(download_bytes(url))) as mask_opened:
                cutout, coverage, reason = render_cutout(
                    source, mask_opened.copy(), padding
                )
        except Exception as exc:  # noqa: BLE001 - ağ/görsel hatasında diğer maskeler sürer
            entries.append(
                OutputEntry(
                    source=job.relative_source,
                    prompt=job.prompt,
                    status="hata",
                    mask_index=index,
                    score=score,
                    box=_box_at(boxes, index),
                    reason=f"maske indirilemedi/işlenemedi: {exc}",
                )
            )
            continue

        if cutout is None:
            entries.append(
                OutputEntry(
                    source=job.relative_source,
                    prompt=job.prompt,
                    status="inceleme",
                    mask_index=index,
                    score=score,
                    box=_box_at(boxes, index),
                    alpha_coverage=round(coverage, 6),
                    reason=reason,
                )
            )
            continue

        output_path = unique_output_path(
            run_dir, job.relative_source, job.prompt, index
        )
        cutout.save(output_path, format="PNG", optimize=True)
        entries.append(
            OutputEntry(
                source=job.relative_source,
                prompt=job.prompt,
                status="tamam",
                output=output_path.name,
                mask_index=index,
                score=score,
                box=_box_at(boxes, index),
                alpha_coverage=round(coverage, 6),
                size=[cutout.width, cutout.height],
            )
        )
    return entries


def checkerboard(size: tuple[int, int], tile: int = 16) -> Image.Image:
    image = Image.new("RGB", size, "#e6e6e6")
    draw = ImageDraw.Draw(image)
    for y in range(0, size[1], tile):
        for x in range(0, size[0], tile):
            if (x // tile + y // tile) % 2:
                draw.rectangle(
                    (x, y, min(x + tile, size[0]), min(y + tile, size[1])),
                    fill="#bdbdbd",
                )
    return image


def create_contact_sheet(run_dir: Path, entries: list[OutputEntry]) -> Path | None:
    completed = [entry for entry in entries if entry.status == "tamam" and entry.output]
    if not completed:
        return None

    cell_width, cell_height, label_height = 300, 270, 44
    columns = min(4, len(completed))
    rows = (len(completed) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * cell_width, rows * cell_height), "#171717")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for index, entry in enumerate(completed):
        col, row = index % columns, index // columns
        x, y = col * cell_width, row * cell_height
        canvas = checkerboard((cell_width, cell_height - label_height))
        with Image.open(run_dir / str(entry.output)) as opened:
            cutout = opened.convert("RGBA")
            cutout.thumbnail((cell_width - 24, cell_height - label_height - 24))
            px = (cell_width - cutout.width) // 2
            py = (cell_height - label_height - cutout.height) // 2
            canvas.paste(cutout, (px, py), cutout)
        sheet.paste(canvas, (x, y))
        label = f"{entry.source} | {entry.prompt} | #{(entry.mask_index or 0) + 1}"
        draw.rectangle(
            (x, y + cell_height - label_height, x + cell_width, y + cell_height),
            fill="#171717",
        )
        draw.text(
            (x + 8, y + cell_height - label_height + 8),
            label[:46],
            fill="#ffffff",
            font=font,
        )

    path = run_dir / "_onizleme.jpg"
    sheet.save(path, "JPEG", quality=90, optimize=True)
    return path


def call_sam3(
    fal_client: Any,
    image_url: str,
    prompt: str,
    max_masks: int,
    retries: int,
) -> dict[str, Any]:
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            result = fal_client.subscribe(
                MODEL_ID,
                arguments={
                    "image_url": image_url,
                    "prompt": prompt,
                    "apply_mask": False,
                    "return_multiple_masks": True,
                    "max_masks": max_masks,
                    "include_scores": True,
                    "include_boxes": True,
                },
            )
            if not isinstance(result, dict):
                raise TypeError("Beklenmeyen SAM 3 yanıt biçimi")
            return result
        except Exception as exc:  # noqa: BLE001 - üçüncü taraf istemci hata sınıfları değişebilir
            last_error = exc
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(str(last_error or "SAM 3 çağrısı başarısız"))


def upload_sources(
    fal_client: Any, sources: list[Path], workers: int
) -> tuple[dict[Path, str], dict[Path, str]]:
    uploaded: dict[Path, str] = {}
    errors: dict[Path, str] = {}

    def upload(path: Path) -> tuple[Path, str]:
        return path, fal_client.upload_file(str(path))

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(upload, path): path for path in sources}
        for future in as_completed(futures):
            path = futures[future]
            try:
                source, url = future.result()
                uploaded[source] = url
                print(f"Yüklendi: {source.name}", flush=True)
            except Exception as exc:  # noqa: BLE001 - üçüncü taraf yükleme hatası raporlanır
                errors[path] = str(exc)
                print(
                    f"Yükleme hatası: {path.name}: {exc}", file=sys.stderr, flush=True
                )
    return uploaded, errors


def write_report(
    run_dir: Path,
    root: Path,
    jobs: list[Job],
    entries: list[OutputEntry],
) -> Path:
    counts: dict[str, int] = {}
    for entry in entries:
        counts[entry.status] = counts.get(entry.status, 0) + 1
    payload = {
        "model": MODEL_ID,
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "source_folder": str(root.resolve()),
        "request_count": len(jobs),
        "counts": counts,
        "entries": [asdict(entry) for entry in entries],
    }
    path = run_dir / "_element_raporu.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Bir klasördeki görsellerden SAM 3 ile toplu şeffaf PNG çıkarır."
    )
    parser.add_argument("folder", type=Path, help="Kaynak medya klasörü")
    parser.add_argument(
        "--prompt",
        action="append",
        default=[],
        help="Her görselde aranacak nesne; birden fazla kez verilebilir",
    )
    parser.add_argument("--manifest", type=Path, help="Dosyaya özel prompt JSON'u")
    parser.add_argument("--out", type=Path, help="Çıktı ana klasörü")
    parser.add_argument(
        "--recursive", action="store_true", help="Alt klasörleri de tara"
    )
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    parser.add_argument("--max-masks", type=int, default=DEFAULT_MAX_MASKS)
    parser.add_argument("--min-score", type=float, default=0.0)
    parser.add_argument("--padding", type=int, default=12)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument(
        "--key-file",
        type=Path,
        default=DEFAULT_KEY_FILE,
        help=f"FAL anahtar dosyası (varsayılan: {DEFAULT_KEY_FILE})",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Yükleme/üretim yapmadan istek planını göster",
    )
    return parser.parse_args(argv)


def validate_args(args: argparse.Namespace) -> None:
    if not args.folder.is_dir():
        raise ValueError(f"Klasör yok: {args.folder}")
    if args.workers < 1 or args.workers > 16:
        raise ValueError("--workers 1..16 arasında olmalı.")
    if args.max_masks < 1 or args.max_masks > 32:
        raise ValueError("--max-masks 1..32 arasında olmalı.")
    if not 0.0 <= args.min_score <= 1.0:
        raise ValueError("--min-score 0..1 arasında olmalı.")
    if args.padding < 0:
        raise ValueError("--padding negatif olamaz.")
    if args.retries < 0 or args.retries > 5:
        raise ValueError("--retries 0..5 arasında olmalı.")


def run(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        validate_args(args)
        root = args.folder.resolve()
        images = discover_images(root, args.recursive)
        if not images:
            raise ValueError("Klasörde desteklenen görsel bulunamadı.")
        manifest = load_manifest(args.manifest)
        jobs = build_jobs(root, images, args.prompt, manifest)
        if not jobs:
            raise ValueError("Hiç nesne isteği yok; --prompt veya --manifest kullan.")
    except (TypeError, ValueError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2

    plan = {
        "images": len({job.source for job in jobs}),
        "requests": len(jobs),
        "jobs": [{"source": job.relative_source, "prompt": job.prompt} for job in jobs],
    }
    if args.dry_run:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0

    if not load_fal_key(args.key_file):
        print(
            "HATA: FAL_KEY tanımlı değil ve anahtar dosyası bulunamadı: "
            f"{args.key_file}",
            file=sys.stderr,
        )
        return 2
    try:
        import fal_client  # type: ignore
    except ImportError:
        print(
            "HATA: fal-client kurulu değil. Aracı `uv run` ile çalıştır.",
            file=sys.stderr,
        )
        return 2

    run_dir = create_run_dir(root, args.out)
    unique_sources = sorted({job.source for job in jobs})
    print(
        f"{len(unique_sources)} görsel, {len(jobs)} nesne isteği → {run_dir}",
        flush=True,
    )
    uploaded, upload_errors = upload_sources(fal_client, unique_sources, args.workers)

    entries: list[OutputEntry] = []
    for job in jobs:
        if job.source in upload_errors:
            entries.append(
                OutputEntry(
                    source=job.relative_source,
                    prompt=job.prompt,
                    status="hata",
                    reason=f"kaynak yüklenemedi: {upload_errors[job.source]}",
                )
            )

    runnable = [job for job in jobs if job.source in uploaded]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(
                call_sam3,
                fal_client,
                uploaded[job.source],
                job.prompt,
                args.max_masks,
                args.retries,
            ): job
            for job in runnable
        }
        for future in as_completed(futures):
            job = futures[future]
            try:
                result = future.result()
                job_entries = process_result(
                    job, result, run_dir, args.padding, args.min_score
                )
                entries.extend(job_entries)
                completed = sum(entry.status == "tamam" for entry in job_entries)
                print(
                    f"İşlendi: {job.relative_source} / {job.prompt} → {completed} PNG",
                    flush=True,
                )
            except Exception as exc:  # noqa: BLE001 - tek iş düşer, batch devam eder
                entries.append(
                    OutputEntry(
                        source=job.relative_source,
                        prompt=job.prompt,
                        status="hata",
                        reason=f"SAM 3 çağrısı başarısız: {exc}",
                    )
                )
                print(
                    f"İş hatası: {job.relative_source} / {job.prompt}: {exc}",
                    file=sys.stderr,
                    flush=True,
                )

    entries.sort(
        key=lambda entry: (
            entry.source.casefold(),
            entry.prompt.casefold(),
            entry.mask_index if entry.mask_index is not None else -1,
        )
    )
    report = write_report(run_dir, root, jobs, entries)
    preview = create_contact_sheet(run_dir, entries)
    completed_count = sum(entry.status == "tamam" for entry in entries)
    review_count = len(entries) - completed_count
    print(f"Tamam: {completed_count} PNG")
    print(f"İnceleme/hata: {review_count}")
    print(f"Rapor: {report}")
    if preview:
        print(f"Önizleme: {preview}")
    return 0 if completed_count > 0 and review_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(run())
