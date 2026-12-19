#!/usr/bin/env python3
"""Claude/Codex JSONL oturumlarindan kaynakli feedback adaylari cikarir."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


KARAR_DESENLERI = {
    "ret": re.compile(
        r"\b(be[gğ]enmed|berbat|k[oö]t[uü]|i[gğ]ren[cç]|olmad[iı]|hayal k[iı]r[iı]kl[iı][gğ][iı]|"
        r"istemiyorum|kald[iı]r|sil(?:in|dir)?|redd|amat[oö]r|generic|yapay)\w*\b",
        re.I,
    ),
    "kabul": re.compile(
        r"\b(be[gğ]endim|be[gğ]endik|g[uü]zel olmu[sş]|harbi iyi|okey|onayl[iı]yorum|"
        r"tam istedi[gğ]im|kals[iı]n|koru(?:nsun)?)\b",
        re.I,
    ),
    "tercih": re.compile(
        r"\b(istiyorum|istemem|olmas[iı]n|olsun|tercih|bundan sonra|her (?:site|component|projede)|"
        r"asla|dokunma|aynen|sadece|daha (?:az|fazla|b[uü]y[uü]k|k[uü][cç][uü]k))\b",
        re.I,
    ),
}

TIP_DESENLERI = {
    "one-cikan-kategoriler": re.compile(r"kategori|category|flexa\b", re.I),
    "one-cikan-lezzetler": re.compile(r"(?:one|[oö]ne) [cç][iı]kan|lezzet|featured|[uü]r[uü]n sun", re.I),
    "dogaltazelezzetli": re.compile(r"do[gğ]al.?taze.?lezzet|\bdtl\b|natural.?fresh", re.I),
    "flex-animasyon": re.compile(r"flex.?anim|atmosferik|scroll.?anlat|storyboard", re.I),
    "menu": re.compile(r"men[uü]|sekme|kategori.?panel", re.I),
}

GENEL_DESEN = re.compile(
    r"bundan sonra|her (?:site|component|projede)|genel kural|kal[iı]c[iı]|asla|hi[cç]bir yerde",
    re.I,
)

SECRET_DESENLERI = [
    re.compile(r"(?i)(api[_ -]?key|token|secret|password|parola)\s*[:=]\s*\S+"),
    re.compile(r"\b(?:sk|ghp|github_pat)_[A-Za-z0-9_-]{12,}\b"),
]


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def redact(text: str) -> str:
    for pattern in SECRET_DESENLERI:
        text = pattern.sub("[REDACTED]", text)
    return text


def excerpt(text: str, limit: int = 360) -> str:
    text = redact(normalize(text))
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def content_text(content) -> str:
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    parts = []
    for item in content:
        if not isinstance(item, dict):
            continue
        if item.get("type") in {"input_text", "text"} and isinstance(item.get("text"), str):
            parts.append(item["text"])
    return "\n".join(parts)


def codex_user_message(obj: dict) -> tuple[str, str] | None:
    if obj.get("type") != "response_item":
        return None
    payload = obj.get("payload") or {}
    if payload.get("type") != "message" or payload.get("role") != "user":
        return None
    return content_text(payload.get("content")), obj.get("timestamp", "")


def claude_user_message(obj: dict) -> tuple[str, str] | None:
    if obj.get("type") != "user":
        return None
    message = obj.get("message") or {}
    if message.get("role") != "user":
        return None
    return content_text(message.get("content")), obj.get("timestamp", "")


def skip_message(text: str) -> bool:
    stripped = text.lstrip()
    return (
        not stripped
        or stripped.startswith("# AGENTS.md instructions")
        or stripped.startswith("<environment_context>")
        or stripped.startswith("<task-notification>")
        or stripped.startswith("<system-reminder>")
        or stripped.startswith("<command-message>")
        or stripped.startswith("✻ Conversation compacted")
        or stripped.startswith("● ")
        or stripped.startswith("• ")
        or stripped.startswith("This session is being continued")
        or stripped.startswith("CODEXA")
        or stripped.startswith("Repo:")
        or stripped.startswith("Çalışma dizini:")
        or stripped.startswith("Sen kör ")
        or stripped.startswith("Sen bir görev agentısın")
        or "<permissions instructions>" in stripped[:500]
        or (
            len(stripped) > 4000
            and any(marker in stripped for marker in ("● Update(", "● Bash(", "⎏ ", "✻ Cooked", "❯ /compact"))
        )
    )


def classify(text: str) -> tuple[list[str], list[str], str]:
    decisions = [name for name, pattern in KARAR_DESENLERI.items() if pattern.search(text)]
    types = [name for name, pattern in TIP_DESENLERI.items() if pattern.search(text)]
    if GENEL_DESEN.search(text):
        scope = "genel-aday"
    elif types:
        scope = "tip-aday"
    else:
        scope = "proje-veya-belirsiz"
    return decisions, types, scope


def load_state(path: Path) -> dict:
    if not path.exists():
        return {"files": {}, "hashes": []}
    return json.loads(path.read_text(encoding="utf-8"))


def write_report(path: Path, events_path: Path, state: dict, added: int) -> None:
    decision_counts: Counter[str] = Counter()
    scope_counts: Counter[str] = Counter()
    type_counts: Counter[str] = Counter()
    total = 0
    if events_path.exists():
        with events_path.open(encoding="utf-8") as handle:
            for line in handle:
                event = json.loads(line)
                total += 1
                decision_counts.update(event["karar_adaylari"])
                scope_counts[event["scope_adayi"]] += 1
                type_counts.update(event["tip_adaylari"])

    def table(counter: Counter[str]) -> str:
        return "\n".join(f"| {key} | {value} |" for key, value in counter.most_common()) or "| yok | 0 |"

    path.write_text(
        "# Feedback Madeni - Aday Raporu\n\n"
        "Bu cikti otomatik aday tespitidir; kullanici karari olarak dogrudan hatta yazilmaz. "
        "Her olay kaynak pointer ile insan incelemesinden gecmelidir.\n\n"
        f"- Toplam aday: **{total}**\n"
        f"- Bu kosuda eklenen: **{added}**\n"
        f"- Taranan oturum dosyasi: **{len(state['files'])}**\n\n"
        "## Karar Adaylari\n\n| Etiket | Adet |\n|---|---:|\n"
        + table(decision_counts)
        + "\n\n## Scope Adaylari\n\n| Scope | Adet |\n|---|---:|\n"
        + table(scope_counts)
        + "\n\n## Tip Sinyalleri\n\n| Tip | Adet |\n|---|---:|\n"
        + table(type_counts)
        + "\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--codex-root", type=Path, default=Path.home() / ".codex/sessions")
    parser.add_argument("--claude-root", type=Path, default=Path.home() / ".claude/projects")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--rebuild", action="store_true")
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    events_path = args.out / "feedback-adaylari.jsonl"
    state_path = args.out / "state.json"
    report_path = args.out / "RAPOR.md"
    if args.rebuild:
        for path in (events_path, state_path):
            path.unlink(missing_ok=True)

    state = load_state(state_path)
    seen_hashes = set(state.get("hashes", []))
    added = 0

    sources = [("codex", args.codex_root, codex_user_message), ("claude", args.claude_root, claude_user_message)]
    with events_path.open("a", encoding="utf-8") as output:
        for surface, root, extractor in sources:
            for path in sorted(root.rglob("*.jsonl")):
                if "subagents" in path.parts:
                    continue
                key = str(path)
                start_line = int(state["files"].get(key, {}).get("lines", 0))
                line_count = 0
                with path.open(encoding="utf-8", errors="replace") as handle:
                    for line_count, raw in enumerate(handle, start=1):
                        if line_count <= start_line:
                            continue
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
                        decisions, types, scope = classify(text)
                        if not decisions:
                            continue
                        normalized = normalize(text)
                        digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
                        if digest in seen_hashes:
                            continue
                        seen_hashes.add(digest)
                        event = {
                            "id": digest[:16],
                            "surface": surface,
                            "timestamp": timestamp,
                            "source": f"{path}:{line_count}",
                            "karar_adaylari": decisions,
                            "scope_adayi": scope,
                            "tip_adaylari": types,
                            "explicitness": "heuristic-aday",
                            "excerpt": excerpt(text),
                        }
                        output.write(json.dumps(event, ensure_ascii=False) + "\n")
                        added += 1
                state["files"][key] = {"lines": line_count, "size": path.stat().st_size}

    state["hashes"] = sorted(seen_hashes)
    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_report(report_path, events_path, state, added)
    print(json.dumps({"added": added, "events": str(events_path), "report": str(report_path)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
