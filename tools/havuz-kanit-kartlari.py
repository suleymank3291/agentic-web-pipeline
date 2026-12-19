#!/usr/bin/env python3
"""Component havuzu TSX dosyalarindan gozlenebilir kanit kartlari uretir."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path


KALICI_BAKEJOY = {
    "DonenPastaStandi",
    "CamFanus",
    "UcKapiliVitrin",
    "MenuSatirlariPolaroid",
    "PastaDilimiKadrani",
    "KarsitSeritGecidi",
}


def has(text: str, pattern: str) -> bool:
    return re.search(pattern, text, re.I | re.M) is not None


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower().replace("ı", "i"))


def card(path: Path, registry_text: str, maden_names: set[str]) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    name = path.stem
    motion = []
    if has(text, r"\bgsap\b|useGSAP"):
        motion.append("gsap")
    if has(text, r"ScrollTrigger|scrollY|addEventListener\([\"']scroll"):
        motion.append("scroll")
    if has(text, r"requestAnimationFrame"):
        motion.append("raf")
    if has(text, r"onMouse|onPointer|pointermove|mousemove|hover:"):
        motion.append("pointer-hover")
    if has(text, r"setInterval|setTimeout"):
        motion.append("timer")
    if has(text, r"@keyframes|animation:"):
        motion.append("css-animation")
    motion = sorted(set(motion)) or ["motion-yok-veya-statik"]

    if "timer" in motion and any(x in motion for x in ("scroll", "pointer-hover")):
        causality = "karma-incele"
    elif "timer" in motion:
        causality = "otonom-risk-incele"
    elif any(x in motion for x in ("scroll", "pointer-hover")):
        causality = "tepkisel-sinyal"
    elif "css-animation" in motion or "raf" in motion:
        causality = "otonom-olabilir-incele"
    else:
        causality = "motion-yok-veya-belirsiz"

    responsive_signals = []
    if has(text, r"@media|matchMedia|innerWidth|useMediaQuery"):
        responsive_signals.append("runtime-veya-css-media")
    if has(text, r"\b(?:sm|md|lg|xl):"):
        responsive_signals.append("tailwind-breakpoint")
    if has(text, r"clamp\(|min\(|max\("):
        responsive_signals.append("fluid-constraint")

    technical = {
        "use_client": has(text, r"^[\"']use client[\"']"),
        "reduced_motion": has(text, r"prefers-reduced-motion|reduceMotion|reducedMotion"),
        "overflow_clip": has(text, r"overflow(?:X|Y)?\s*[:=][^\n]*clip|overflow-clip"),
        "cleanup_signal": has(text, r"ctx\.revert|removeEventListener|cancelAnimationFrame|clearInterval|clearTimeout"),
        "image_count_literals": len(re.findall(r"<(?:img|Image)\b", text)),
        "line_count": text.count("\n") + 1,
    }

    comments = re.findall(r"(?://|/\*)\s*(?:kaynak|source)\s*:?\s*([^\n*]+)", text, re.I)
    registry_hit = name in KALICI_BAKEJOY or name.lower() in registry_text.lower()
    maden_hit = slug(name) in maden_names
    if name in KALICI_BAKEJOY:
        acceptance = "havuzda-kalici-kullanici-karari"
    else:
        acceptance = "bilinmiyor"

    return {
        "component": name,
        "path": str(path),
        "kabul_kaniti": acceptance,
        "statik_kompozisyon": "insan-incelemesi-gerekli",
        "motion_nedenselligi": causality,
        "motion_sinyalleri": motion,
        "responsive": {
            "durum": "sinyal-var" if responsive_signals else "bilinmiyor",
            "sinyaller": responsive_signals,
        },
        "transfer": "insan-incelemesi-gerekli",
        "teknik": technical,
        "provenance": {
            "source_comments": [x.strip() for x in comments[:5]],
            "registry_hit": registry_hit,
            "maden_hit": maden_hit,
        },
        "not": "Otomatik kod sinyali; estetik veya transfer onayi degildir.",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sections", type=Path, required=True)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--maden", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    registry_text = args.registry.read_text(encoding="utf-8", errors="replace") if args.registry.exists() else ""
    maden_names = {slug(p.stem.removeprefix("havuz-")) for p in args.maden.glob("havuz-*.md")}
    cards = [card(path, registry_text, maden_names) for path in sorted(args.sections.glob("*.tsx"))]
    (args.out / "havuz-kartlari.json").write_text(
        json.dumps({"schema_version": 1, "cards": cards}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    acceptance = Counter(item["kabul_kaniti"] for item in cards)
    motion = Counter(item["motion_nedenselligi"] for item in cards)
    report = [
        "# Havuz Kanit Kartlari - Otomatik On Rapor",
        "",
        "Bu rapor kod sinyallerini ozetler; estetik kalite veya kullanici kabulunu otomatik ilan etmez.",
        "",
        f"- Section componenti: **{len(cards)}**",
        f"- Kullanici karariyla havuzda kalici oldugu kanitli: **{acceptance['havuzda-kalici-kullanici-karari']}**",
        f"- Kabul kaniti bilinmeyen: **{acceptance['bilinmiyor']}**",
        f"- Maden notuyla koddan analiz edilmis: **{sum(1 for item in cards if item['provenance']['maden_hit'])}**",
        f"- Reduced-motion sinyali bulunan: **{sum(1 for item in cards if item['teknik']['reduced_motion'])}**",
        "",
        "## Motion Nedenselligi",
        "",
        "| Durum | Adet |",
        "|---|---:|",
    ]
    report.extend(f"| {key} | {value} |" for key, value in motion.most_common())
    report.extend(["", "## Kullanici Karariyla Havuzda Kalanlar", ""])
    report.extend(
        f"- `{item['component']}`"
        for item in cards
        if item["kabul_kaniti"] == "havuzda-kalici-kullanici-karari"
    )
    risk_cards = [
        item for item in cards if item["motion_nedenselligi"] in {"otonom-risk-incele", "karma-incele"}
    ]
    report.extend(["", "## Motion Inceleme Kuyrugu", ""])
    report.extend(
        f"- `{item['component']}` - {item['motion_nedenselligi']} ({', '.join(item['motion_sinyalleri'])})"
        for item in risk_cards
    )
    report.extend(
        [
            "",
            "## Inceleme Sirasi",
            "",
            "1. Kullanici kabul/gecmis kaniti kaynak pointer ile tamamlanir.",
            "2. Statik kompozisyon ve marka-transfer karari insan/critic incelemesiyle yazilir.",
            "3. Timer/otonom-risk sinyalleri motion-tepki kuralina gore gozden gecirilir.",
            "4. Bilinmeyen alanlar kanit gelmeden olumlu etikete yukseltilmez.",
            "",
        ]
    )
    (args.out / "RAPOR.md").write_text("\n".join(report), encoding="utf-8")
    print(json.dumps({"cards": len(cards), "out": str(args.out)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
