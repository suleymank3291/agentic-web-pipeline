#!/usr/bin/env python3
"""
Optik Referans — kapı bekçili metin→PNG render aracı.

Hacimli, "özü yetsin" türü referans metnini (scrape JSON, yorum dökümü,
caption listesi) yoğun ama okunaklı PNG sayfalarına çevirir. Agent metin
yerine PNG'yi Read eder → context'e daha az token girer.

GARANTİ MEKANİZMASI (maliyet kapısı):
  - metin token tahmini: karakter / 4  (kasıtlı DÜŞÜK tahmin → kapı sertleşir;
    Türkçe/JSON gerçekte ~2.5-3 karakter/token yakar)
  - görüntü token: piksel / 750  (API görüntü fiyat formülü)
  - yalnızca  görüntü_token <= GATE_RATIO * metin_token  ise PNG üretilir.
    Geçemezse hiçbir şey üretilmez, metin kullanılır → "asla daha kötü olmaz".

SERT SINIR: kod, config, birebir kopyalanacak metin için KULLANILMAZ.
Sadece gist-level içerik (ton/tema analizi, yorum seçimi, envanter taraması).

Kullanım:
  python3 optik-referans.py <girdi.txt|json> [--out DIR] [--font-size N]
                            [--gate 0.6] [--force]
"""

import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# Tek görüntünün API token tavanı ~4784 token ≈ 3.588M piksel (2576px uzun
# kenar sınırının altında kalacak kare): 1880x1880 = 3.53M px ≈ 4712 token.
PAGE_W = 1880
PAGE_H = 1880
MARGIN = 24
TOKENS_PER_PIXEL = 1 / 750
TEXT_CHARS_PER_TOKEN = 4.0  # kasıtlı iyimser (metni ucuz sayar → kapı sert)


def load_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        try:
            # JSON'u kompakt yeniden yaz: girinti/boşluk piksel israfıdır
            data = json.loads(raw)
            return json.dumps(data, ensure_ascii=False, separators=(",", ":"), indent=None)
        except json.JSONDecodeError:
            pass
    return raw


def wrap_lines(text: str, cols: int) -> list[str]:
    lines = []
    for src in text.split("\n"):
        if not src:
            lines.append("")
            continue
        while len(src) > cols:
            lines.append(src[:cols])
            src = src[cols:]
        lines.append(src)
    return lines


def render(text: str, out_dir: Path, stem: str, font_size: int) -> list[Path]:
    font = ImageFont.truetype(FONT_PATH, font_size)
    # monospace: tek karakter genişliğini ölç
    bbox = font.getbbox("M")
    char_w = bbox[2] - bbox[0]
    line_h = math.ceil(font_size * 1.18)
    cols = (PAGE_W - 2 * MARGIN) // char_w
    rows = (PAGE_H - 2 * MARGIN) // line_h

    lines = wrap_lines(text, cols)
    pages = []
    for p in range(0, len(lines), rows):
        chunk = lines[p : p + rows]
        # son sayfayı içeriğe göre kısalt: boş piksel = boşa token
        h = min(PAGE_H, 2 * MARGIN + len(chunk) * line_h)
        img = Image.new("L", (PAGE_W, h), 255)
        draw = ImageDraw.Draw(img)
        y = MARGIN
        for line in chunk:
            draw.text((MARGIN, y), line, font=font, fill=0)
            y += line_h
        out = out_dir / f"{stem}-f{font_size}-p{len(pages)+1:02d}.png"
        img.save(out)
        pages.append(out)
    return pages


def image_tokens(paths: list[Path]) -> int:
    total = 0
    for p in paths:
        with Image.open(p) as img:
            total += math.ceil(img.width * img.height * TOKENS_PER_PIXEL)
    return total


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("input", type=Path)
    ap.add_argument("--out", type=Path, default=None)
    # 10px: 2026-07-05 kalibrasyonu — z-burger caption JSON'unda kapı 0.42 ile
    # geçti, sonnet gist-eval 10/10 (bkz. site-tools/README.md).
    ap.add_argument("--font-size", type=int, default=10)
    ap.add_argument("--gate", type=float, default=0.6)
    ap.add_argument("--force", action="store_true",
                    help="kapıyı geçemese de üret (sadece kalibrasyon/test için)")
    args = ap.parse_args()

    text = load_text(args.input)
    out_dir = args.out or args.input.parent / "optik"
    out_dir.mkdir(parents=True, exist_ok=True)

    text_tok = math.ceil(len(text) / TEXT_CHARS_PER_TOKEN)
    pages = render(text, out_dir, args.input.stem, args.font_size)
    img_tok = image_tokens(pages)
    ratio = img_tok / text_tok if text_tok else float("inf")
    passed = ratio <= args.gate

    report = {
        "input": str(args.input),
        "chars": len(text),
        "text_tokens_est_conservative": text_tok,
        "image_tokens": img_tok,
        "pages": len(pages),
        "font_size": args.font_size,
        "ratio": round(ratio, 3),
        "gate": args.gate,
        "gate_passed": passed,
        "savings_min_pct": round((1 - ratio) * 100, 1),
        "outputs": [str(p) for p in pages],
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

    if not passed and not args.force:
        for p in pages:
            p.unlink()
        print("KAPI GEÇİLEMEDİ → PNG'ler silindi, metni olduğu gibi kullan.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    main()
