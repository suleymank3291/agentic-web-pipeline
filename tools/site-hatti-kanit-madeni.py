#!/usr/bin/env python3
"""Site hatti sabit parcalari ve menu scrape icin kaynakli oturum adaylari cikarir."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "feedback_madeni", Path(__file__).with_name("feedback-madeni.py")
)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("feedback-madeni.py yuklenemedi")
_FEEDBACK = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_FEEDBACK)
claude_user_message = _FEEDBACK.claude_user_message
codex_user_message = _FEEDBACK.codex_user_message
excerpt = _FEEDBACK.excerpt
normalize = _FEEDBACK.normalize
skip_message = _FEEDBACK.skip_message


KONULAR = {
    "navbar": re.compile(r"\b(navbar|navigation|nav bar|men[uü] butonu|logo.{0,40}nav)", re.I),
    "hero": re.compile(r"\bhero\b|kahraman", re.I),
    "arayazi": re.compile(r"ara\s*yaz[iı]|arayaz[iı]|ge[cç]i[sş].{0,20}(?:yaz[iı]|band)", re.I),
    "sosyal-medya": re.compile(r"sosyal medya|instagram|reels?|thumbnail", re.I),
    "yorumlar": re.compile(r"yorumlar|google yorum|m[uü][sş]teri yorum", re.I),
    "menu-sayfasi": re.compile(r"men[uü] (?:sayfa|tasar)|kategori.{0,30}(?:sekme|panel)|sekme.{0,30}kategori", re.I),
    "hakkimizda": re.compile(r"hakk[iı]m[iı]zda|about(?: us)?", re.I),
    "iletisim": re.compile(r"ileti[sş]im|google maps|harita|adres|telefon", re.I),
    "footer": re.compile(r"\bfooter\b|sayfa alt[iı]", re.I),
    "menu-scrape": re.compile(
        r"yemeksepeti|simpra|simprasuite|getir(?:'de|'den| yemek| platform| men[uü])|qr.?men[uü]|men[uü].{0,20}(?:scrape|kaz[iı]|[cç]ek|indir)|"
        r"(?:scrape|kaz[iı]|[cç]ek|indir).{0,20}men[uü]",
        re.I,
    ),
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--codex-root", type=Path, default=Path.home() / ".codex/sessions")
    parser.add_argument("--claude-root", type=Path, default=Path.home() / ".claude/projects")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    events: list[dict] = []
    seen: set[str] = set()
    sources = [
        ("codex", args.codex_root, codex_user_message),
        ("claude", args.claude_root, claude_user_message),
    ]
    for surface, root, extractor in sources:
        for path in sorted(root.rglob("*.jsonl")):
            if "subagents" in path.parts:
                continue
            with path.open(encoding="utf-8", errors="replace") as handle:
                for line_no, raw in enumerate(handle, start=1):
                    try:
                        obj = json.loads(raw)
                    except json.JSONDecodeError:
                        continue
                    extracted = extractor(obj)
                    if not extracted:
                        continue
                    text, timestamp = extracted
                    if skip_message(text):
                        continue
                    topics = [name for name, pattern in KONULAR.items() if pattern.search(text)]
                    if not topics:
                        continue
                    normalized = normalize(text)
                    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
                    if digest in seen:
                        continue
                    seen.add(digest)
                    events.append(
                        {
                            "id": digest[:16],
                            "surface": surface,
                            "timestamp": timestamp,
                            "source": f"{path}:{line_no}",
                            "konular": topics,
                            "excerpt": excerpt(text, limit=700),
                        }
                    )

    events.sort(key=lambda item: (item["timestamp"], item["source"]))
    events_path = args.out / "site-hatti-adaylari.jsonl"
    with events_path.open("w", encoding="utf-8") as handle:
        for event in events:
            handle.write(json.dumps(event, ensure_ascii=False) + "\n")

    counts: Counter[str] = Counter()
    for event in events:
        counts.update(event["konular"])
    rows = "\n".join(f"| {topic} | {count} |" for topic, count in counts.most_common())
    (args.out / "SITE-HATTI-ADAY-RAPORU.md").write_text(
        "# Site Hatti Kanit Madeni - Aday Raporu\n\n"
        "Bu dosya anahtar-sozcuk adaylaridir; kanonik kural degildir. Kaynak satiri elle "
        "okunmadan hatta damlatilmaz.\n\n"
        f"- Toplam benzersiz aday: **{len(events)}**\n\n"
        "| Konu | Aday |\n|---|---:|\n" + rows + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"events": len(events), "counts": counts}, ensure_ascii=False, default=dict))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
