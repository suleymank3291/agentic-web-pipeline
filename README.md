# Agentic Web Pipeline

**A multi-agent production system I built and run to ship client websites with LLM coding agents.**
It is the operating manual, role prompts, verification tooling and coordination protocol behind
18 client website projects for local businesses (restaurants, bakeries, cafés, butchers).

> The documents are written in Turkish because they are the live working copies the agents read
> every day. This README is the English map.

---

## Why this exists

A single LLM agent asked to "build a premium website" drifts: generic layouts, broken mobile views,
regressions after the third revision, and lessons that are lost when the context window resets.
This repository is the answer I converged on after months of production work:

- **Split the work into roles** with narrow contracts instead of one long prompt.
- **Make every handoff a written artifact** (a narrative spec, a handoff note, a contract) so any
  agent — from any vendor — can pick up where another stopped.
- **Measure agents like instruments**: blind reproduction tests, machine-checkable contracts,
  and an error taxonomy that decides *which* instruction file gets fixed.
- **Compound the lessons**: user feedback is mined from session transcripts and distilled into the
  canonical rule files, so the same mistake is not made twice.

It runs across **Claude Code and OpenAI Codex** in parallel; the role files are vendor-neutral
"intent contracts" rather than tool lists.

---

## Architecture

```mermaid
flowchart LR
    W[Live reference site] --> D[1 · Decoder<br/>reads real bundle code,<br/>not screenshots]
    D --> N[(Narrative pool<br/>precise, code-ready<br/>component specs)]
    N --> G[4 · Designer<br/>composes NEW components<br/>from abstract principles]
    G --> N
    N --> C[3 · Coder<br/>source-blind: sees only<br/>the narrative + repo]
    C --> J{Judge<br/>contract assertions<br/>in a real browser}
    J -- deviation --> T[Error taxonomy<br/>which file is wrong?]
    T -- fix the instruction,<br/>rerun a fresh agent --> D
    J -- pass --> H[Human taste gate]
```

| Role | File | Contract |
|---|---|---|
| **Decoder** | [`agents/1-decoder.md`](agents/1-decoder.md) | Reverse-engineers a live component from its *actual* JS/CSS bundle (windowed reads to stay inside the token budget). Never writes code. |
| **Describer** | [`agents/2-describer.md`](agents/2-describer.md) | Turns the analysis into a narrative spec closed to interpretation — structure, mechanics, every animation parameter, responsive rules. |
| **Coder** | [`agents/3-coder.md`](agents/3-coder.md) | Builds from the narrative alone. Deliberately blind to the source site so it can act as a measuring instrument. |
| **Designer** | [`agents/4-designer.md`](agents/4-designer.md) | Designs new components from the narrative pool; reference ≠ copy (only abstract principles may cross over). |

### Calibrating agents like instruments

The interesting part is not the prompts but how they were tuned
([`agents/CALIBRATION-NOTES.md`](agents/CALIBRATION-NOTES.md)):

1. A decoder writes a narrative of a live component.
2. A **fresh, source-blind coder** rebuilds it from that narrative only.
3. The judge compares the rebuild with the original on **invariants** (mechanics, layer order,
   easing/progress, responsive behaviour) — not on pixels.
4. Every deviation is classified into one of four buckets:
   **spec gap · analysis gap · coder-instruction gap · single-run model variance.**
   Only the first three change an instruction file; variance is re-run before anything is
   "fixed", which keeps the prompts from over-fitting to one bad sample.
5. The first output is never hand-patched — the instruction is fixed and a *new* agent reruns
   from zero, so patches cannot mask the real defect.

The narrative language reached ~95% blind-rebuild fidelity across 11 component types before the
designer role was enabled.

### Machine-checkable acceptance

[`judge/engine.py`](judge/engine.py) runs a JSON contract ([`contracts/schema.json`](contracts/schema.json))
against a page in a headless browser: semantic roles, computed styles and geometry at given scroll
positions. Pass/fail fixtures live in [`judge/tests/`](judge/tests/). An example contract and the
narrative + evidence file it was derived from are in [`contracts/`](contracts/) and
[`examples/`](examples/).

---

## Production pipelines

- [`pipelines/site-pipeline.md`](pipelines/site-pipeline.md) — the canonical end-to-end flow for a
  client site: project scaffold → content harvesting (Instagram, delivery-platform menus) →
  **identity synthesis** (the agent infers the brand's character from captions and posters) →
  work packages → acceptance gates → deploy. Includes the cross-session rules that made it reliable:
  a mandatory `handoff.md` updated after every prompt, session hygiene at stage boundaries,
  an attempt budget ("two failures without new evidence → stop and report"), and a verification
  budget so agents don't burn tool calls on screenshots.
- [`pipelines/component-design-pipeline.md`](pipelines/component-design-pipeline.md) — designing an
  original section: inventory → concepts the human picks *visually* → gap-free spec → build.
  Three independent gates (taste, spec completeness, implementation fidelity) and a
  "brand necessity test" that rejects generic concepts.

## Craft rules (distilled lessons)

[`craft/`](craft/) holds the rules agents load at the relevant step — design language and reference
quarantine, Next.js/GSAP implementation traps, typography, and multi-agent operations
(never kill another agent's dev server, re-read before every edit, where a lesson must be written).
Every rule there came from a real failure; the post-mortem protocol forbids "lesson diaries" and
requires writing the rule into the canonical file instead.

## Tooling

[`tools/`](tools/) — Python utilities the agents call:

| Tool | What it does |
|---|---|
| `feedback-madeni.py` | Mines Claude Code / Codex JSONL session transcripts for user corrections and turns them into sourced feedback candidates — the input to rule updates. |
| `optik-referans.py` | Renders bulky gist-level text (reviews, captions, menus) into PNG pages **only when** the image costs fewer tokens than the text — a context-budget gate. |
| `bellek-senkron.py` | Two-way sync between Claude's memory folder and Codex's memory bridge, with union-merge of the index. |
| `menu-dogrula.py` | Read-only acceptance validator for scraped menu data. |
| `palet-kontrast.py` | WCAG contrast check that treats dividers and control borders as separate tokens (3:1) from text (4.5:1). |
| `site-a11y-tara.py` | Accessibility sweep for a built site. |
| `yerel-element-ayir.py` / `toplu-element-ayir.py` | Pixel-preserving element extraction from posters/photos (MobileSAM locally, fal.ai in batch). |
| `normalize-media.py`, `havuz-kanit-kartlari.py`, `site-hatti-kanit-madeni.py` | Media normalisation and evidence cards for the component pool and pipeline maintenance. |

---

## What I learned building it

- **Prompts are code**: they need tests, versioning and root-cause fixes, not ad-hoc patches.
- **Written handoffs beat long context.** Most quality loss came from context resets, not model skill.
- **Blind measurement isolates which layer is broken** — without it every failure looks like a prompt problem.
- **Constrain from real rejections only.** Rules are added from the client's actual "no"s, not guesses,
  so the agents keep creative room inside the boundaries.

## Context

Built and used in my freelance web work alongside a Computer Engineering degree at Ankara University.
The client sites, the shared backend product and the component library live in private repositories;
this repository is the publishable part of the system.
