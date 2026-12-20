[繁體中文](./README.md) ｜ **English**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg">
  <img alt="Deep Reading & Visual Synthesis" src="./assets/banner-light.svg" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/pipeline-badges-en-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/pipeline-badges-en-light.svg">
  <img alt="Workflow: 01 Ingest Sources → 02 Guided Reading → 03 Style & Layout → 04 5 Visual Outputs → 05 Auto QA Delivery" src="./assets/pipeline-badges-en-light.svg" width="100%">
</picture>

[Why This Skill](#why) · [5 Output Formats](#formats) · [Showcase](#showcase) · [Quick Start](#quickstart) · [Architecture](#architecture) · [License](#feedback)

---

<a id="why"></a>

## 💡 Why This Skill?

Dropping long articles, videos, or raw data tables into a generic AI prompt often gives you forgettable summaries, miscalculated numbers, and inconsistent visual formatting across sessions.

**Deep Reading & Visual Synthesis** turns your AI assistant into a **structured thinking partner** paired with a **deterministic visual publishing engine**:

> [!TIP]
> **Key Highlights**
> 1. **Pre-Alignment & Guided Understanding First (with Fast-Track Support)**: Automatically archives web pages, YouTube transcripts, PDFs, Word docs, Google Docs/Sheets (including embedded links), or single/multi-CSV datasets; runs a quick Gate 1 alignment to dynamically tailor reading depth plus optional 0-read helpers (strict anti-hallucination citation ledger, scoped web research, dual-track CSV codebook prep with a token-saver prompt pack, doc-only/GA4 tracking guardrails, and an opt-in massive-corpus graph index not recommended for general reading), or skips straight to synthesis on command.
> 2. **Clear Triplet Menus & One-Time Style Setup**: All user choices use standardized Chinese triplet menus ("Name | One-line Definition | Impact on Output"). First-time users build their own perceptually balanced color palette and 8-slot writing style profile, safely isolated via `.gitignore`.
> 3. **Automated Visual, Balance & Precision QA Before Delivery**: Deterministic Python/Playwright renderers handle layout spacing, diverging-bar horizontal centering, configurable prose numeric precision, cross-chart color locking, and collision checks, cleaning up temporary files before final handoff.

---

<a id="formats"></a>

## 🎨 Five Output Formats

| Format | Deliverable | Best For | Key Capability |
| :--- | :--- | :--- | :--- |
| **A · Knowledge Map** | High-res panoramic `.png` | Grasping complex articles, frameworks, or comparisons at a glance | Collision-free Swiss grid layout with lossless multi-chart splitting |
| **B · Report & Column** | Print-grade A4 `.pdf` or `.md` column | Formal research notes, executive briefs, or editorial columns | Embedded portrait diagrams in PDF; selectable prose precision (intuitive rounded vs. exact numbers) |
| **C · Slide Deck** | 16:9 `.pptx` presentation | Talks, class presentations, and executive briefings | Viewing-distance typography, 13 layout families, 3-stage visual QA |
| **D · Quantitative Charts** | High-res `.png` (5 families, 30+ types) | Data journalism, empirical analysis, or standalone poster charts | 3-tier visual spectrum (Clean Standard for prose companions / Poster-Style Annotated for standalone no-prose contexts / Creative Metaphor), auto-balanced diverging bars & locked colors |
| **E · Web Dashboard** | Zero-backend web app / Looker Studio | Interactive exploration with filters, tooltips, and benchmark tracking | 9-step guided spec (`02e_dashboard_spec.md`), live Google Sheets sync (zero stale local fallback) / offline bundle / Looker Studio, optional GA4 tracking & dual-viewport (`1280px` + `390px`) collision/aesthetic QA |

---

<a id="showcase"></a>

## 🖼️ Output Showcase

All examples below were generated from public research articles and open government datasets (private notes and personal profiles are strictly excluded via `.gitignore`):

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="./assets/showcase/01_knowledge_map_mckinsey.png">
        <img src="./assets/showcase/01_knowledge_map_mckinsey.png" alt="Format A Knowledge Map: Enterprise AI Transformation" width="100%">
      </a>
      <br />
      <strong>Format A · Knowledge Map</strong><br />
      Synthesizes a dense strategy article into structured problem roots, four core pillars, and real-world case evidence without overlapping labels.
    </td>
    <td width="50%" valign="top">
      <a href="./assets/showcase/02_chart_scissors_standard.png">
        <img src="./assets/showcase/02_chart_scissors_standard.png" alt="Format D Standard Chart: Tourism Scissors Gap" width="100%">
      </a>
      <br />
      <strong>Format D · Editorial Line &amp; Gap Chart</strong><br />
      Highlights multi-year divergence using clean direct labels, shaded gap bands, and structured source footnotes.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="./assets/showcase/03_chart_horizon_creative.png">
        <img src="./assets/showcase/03_chart_horizon_creative.png" alt="Format D Creative Metaphor: Horizon Mirror Area Chart" width="100%">
      </a>
      <br />
      <strong>Format D · Creative Metaphor Mode</strong><br />
      Reimagines the same dataset as an above/below horizon mirror with a 1:1 flipped reference line to make imbalance immediately intuitive.
    </td>
    <td width="50%" valign="top">
      <a href="./assets/showcase/04_chart_momentum_arrows.png">
        <img src="./assets/showcase/04_chart_momentum_arrows.png" alt="Format D Bidirectional Momentum Arrows Chart" width="100%">
      </a>
      <br />
      <strong>Format D · Bidirectional Momentum Arrows</strong><br />
      Encodes direction and magnitude between two metrics simultaneously with an aligned delta column on the right.
    </td>
  </tr>
</table>

---

<a id="quickstart"></a>

## 🚀 Quick Start

1. **Clone the repository** (works 100% locally—no cloud accounts required):
   ```bash
   git clone https://github.com/markyang20040112-source/deep-reading-and-visual-synthesis.git
   ```
2. **Install core Python dependencies** (Python 3.10+ recommended):
   ```bash
   pip install matplotlib numpy pandas
   ```
3. **Start a session**:
   Provide an article URL, YouTube link, PDF/Word file, or dataset to your AI agent. On first run, an interactive onboarding wizard guides you through a 1-minute setup for your personal palette and writing style.

<details>
<summary>🔧 Optional Dependencies & 8-Suite Regression Test Command</summary>

- **Optional packages for PDF, PPTX, and automatic web/document ingestion**:
  ```bash
  pip install Pillow python-pptx playwright pymupdf pymupdf4llm python-docx requests youtube-transcript-api
  playwright install chromium
  ```
- **Optional package for massive corpora / full codebases (not recommended for general reading)**: install `graphifyy` from PyPI only when indexing ≥15 documents, >100k words, or an entire codebase.
- **Optional cross-platform reader (not recommended by default)**: for Bilibili/V2EX/social sources or captionless transcription, the agent asks before installing [Agent-Reach](https://github.com/Panniantong/Agent-Reach) from its official GitHub Release zip (never install the unrelated `agent-reach` package on PyPI).
- **Run all 8 automated safety-net test suites**:
  ```bash
  py .agents/skills/deep-reading-and-visual-synthesis/tests/run_all.py
  ```

</details>

---

<a id="architecture"></a>

## 🏗️ Architecture Overview

![Deep Reading & Visual Synthesis System Architecture](./技能說明與架構圖/skill_architecture_overview.png)

> 📖 For the complete module-by-module specification in Traditional Chinese, see [技能介紹與架構指南.md](./技能說明與架構圖/技能介紹與架構指南.md) and the tree router [SKILL.md](./.agents/skills/deep-reading-and-visual-synthesis/SKILL.md).

```mermaid
flowchart LR
    S0["01 Ingest Sources<br/>Web / Video / PDF / Multi-CSV"] --> P1["02 Align & Guided Reading<br/>Dynamic Depth · Ledger · Codebook"]
    P1 --> Trunk["03 Triplet Menus & Blueprint<br/>Visual Spectrum · Style · Palette"]
    Trunk --> Formats["04 5 Visual Outputs<br/>A Map · B PDF · C Slides · D Charts · E Web"]
    Formats --> QA["05 Auto QA Delivery<br/>Collision · Balance · Precision · Color Lock"]
```

---

<a id="feedback"></a>

## 💬 Feedback & License

- **Bug Reports, Ideas & Showcase Sharing**: Open a structured form on [GitHub Issues](https://github.com/markyang20040112-source/deep-reading-and-visual-synthesis/issues) (matching the built-in `FR-*` feedback categories, bug reports, or Showcase & Mod Share), or submit after a session via the built-in 3-channel feedback reporter—both support optional showcase URL, contact info, and sharing preference (never required).
- **License**: Released under the [MIT License](./LICENSE) (`Copyright (c) 2026 Mark Yang`).
- **Third-Party Optional Integration**:
  - The high-threshold optional Phase 1 helper `corpus_graph` (not required or recommended for normal reading) bridges the open-source [Graphify](https://github.com/Graphify-Labs/graphify) CLI (Apache-2.0 License, by Graphify Labs) via subprocess. This repository includes and modifies zero upstream Graphify source code; this is an independent community integration not affiliated with or endorsed by Graphify Labs.
  - `ingest_source_material.py` supports an optional [Jina Reader](https://github.com/jina-ai/reader) (`r.jina.ai`) fallback strictly for public JS-rendered blank shells (never triggered on 401/403/429, CAPTCHAs, private hosts, or when disabled in offline/allowlist modes). `auto_research` optionally documents [Agent-Reach](https://github.com/Panniantong/Agent-Reach) (MIT License, no upstream code bundled, installed on demand from official GitHub Releases only with user consent).
