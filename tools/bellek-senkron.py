#!/usr/bin/env python3
"""Claude bellek klasörü ↔ Codex köprü klasörü iki yönlü senkron.

Kurallar:
- Yalnız *.md dosyaları; `_` ile başlayanlar hariç (agent-içi loglar).
- Tek tarafta olan dosya diğerine kopyalanır. İki tarafta da varsa ve içerik
  farklıysa mtime'ı YENİ olan kazanır (copy2, mtime korunur). ASLA silme yok.
- MEMORY.md özel: iki indeks union-merge edilir — taban = mtime'ı yeni taraf,
  eski taraftaki hedefi tabanda olmayan `- [..](dosya.md)` satırları sona eklenir;
  sonuç iki tarafa da yazılır.
Elle koşum: python3 bellek-senkron.py   (cron günlük koşuyor)
"""
import re, shutil, sys, time
from pathlib import Path

CL = Path.home() / ".claude/projects/<project>/memory"
BR = Path.home() / ".codex/memories/claude-desktop-memory"
LOG = Path(__file__).with_name("bellek-senkron.log")

def bullets(text):
    out = {}
    for line in text.splitlines():
        m = re.match(r"- \[.*?\]\(([^)]+)\)", line.strip())
        if m:
            out[m.group(1)] = line.rstrip()
    return out

def merge_memory_md():
    a, b = CL / "MEMORY.md", BR / "MEMORY.md"
    if not a.exists() or not b.exists():
        return []
    base, other = (a, b) if a.stat().st_mtime >= b.stat().st_mtime else (b, a)
    bt, ot = base.read_text(), other.read_text()
    have = bullets(bt)
    extra = [line for tgt, line in bullets(ot).items() if tgt not in have]
    merged = bt.rstrip("\n") + ("\n" + "\n".join(extra) if extra else "") + "\n"
    changed = []
    for p in (a, b):
        if p.read_text() != merged:
            p.write_text(merged)
            changed.append(f"MEMORY.md<-merge({p.parent.name}, +{len(extra)} satır)")
    return changed

def sync_pair():
    actions = []
    names = set()
    for d in (CL, BR):
        names |= {p.name for p in d.glob("*.md")
                  if not p.name.startswith("_") and p.name != "MEMORY.md"}
    for n in sorted(names):
        a, b = CL / n, BR / n
        if a.exists() and not b.exists():
            shutil.copy2(a, b); actions.append(f"{n} → köprü")
        elif b.exists() and not a.exists():
            shutil.copy2(b, a); actions.append(f"{n} → claude")
        elif a.read_bytes() != b.read_bytes():
            src, dst = (a, b) if a.stat().st_mtime >= b.stat().st_mtime else (b, a)
            shutil.copy2(src, dst)
            actions.append(f"{n} → {'köprü' if dst is b else 'claude'} (yeni mtime)")
    actions += merge_memory_md()
    return actions

if __name__ == "__main__":
    if not CL.is_dir() or not BR.is_dir():
        sys.exit(f"klasör yok: {CL if not CL.is_dir() else BR}")
    acts = sync_pair()
    stamp = time.strftime("%Y-%m-%d %H:%M")
    line = f"[{stamp}] {len(acts)} işlem" + (": " + "; ".join(acts) if acts else " (fark yok)")
    with open(LOG, "a") as f:
        f.write(line + "\n")
    print(line)
