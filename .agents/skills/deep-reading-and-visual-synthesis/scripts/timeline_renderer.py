"""Reusable Format B (A4 PDF) HTML+SVG timeline components and Print-CSS helpers.

Provides three topic-agnostic timeline topologies optimized for A4 portrait printing:
1. B+ Polarity Center-Spine Timeline (`render_center_spine_timeline`):
   - Left/right alternating or clash-comparison cards anchored on a continuous spine.
   - Optional dual-side ambient temperature washes (left positive / right pressure).
   - Optional branch semantic weights (`core` thick solid vs. `context` thin dashed).
   - Optional directed causal dashed arrows (`left`, `right`, `both`) on clash rows.
   - Multi-actor hanging-indent segment rows inside cards.
2. G One-Page Serpentine S-Curve Timeline (`render_serpentine_timeline`):
   - Strictly scoped to single-perspective linear evolution (SOP, product iteration,
     biography, statute amendment history) packed onto one A4 overview block.
3. Horizontal Stage Ribbon (`render_horizontal_ribbon`):
   - Compact 3-5 step chapter overview strip.
"""

from __future__ import annotations

import html
import itertools
from typing import Any, Dict, List, Mapping, Sequence, Tuple

_TL_MARKER_SEQ = itertools.count(1)
_SERP_MARKER_SEQ = itertools.count(1)

DEFAULT_ACTORS: Dict[str, Dict[str, str]] = {
    "primary": {
        "label": "主軸／核心方",
        "short_tag": "主軸",
        "accent": "#1D4ED8",
        "tint": "#EFF6FF",
        "border": "#93C5FD",
        "ink": "#1E3A8A",
    },
    "secondary": {
        "label": "外部／關鍵方",
        "short_tag": "關鍵方",
        "accent": "#5B21B6",
        "tint": "#F5F3FF",
        "border": "#C4B5FD",
        "ink": "#4C1D95",
    },
    "positive": {
        "label": "正向／推進",
        "short_tag": "推進",
        "accent": "#15803D",
        "tint": "#F0FDF4",
        "border": "#86EFAC",
        "ink": "#14532D",
    },
    "negative": {
        "label": "負向／壓力",
        "short_tag": "壓力",
        "accent": "#B91C1C",
        "tint": "#FEF2F2",
        "border": "#FCA5A5",
        "ink": "#7F1D1D",
    },
    "teal": {
        "label": "產業／制度",
        "short_tag": "制度",
        "accent": "#0F766E",
        "tint": "#F0FDFA",
        "border": "#5EEAD4",
        "ink": "#115E59",
    },
    "amber": {
        "label": "轉折／警訊",
        "short_tag": "轉折",
        "accent": "#B45309",
        "tint": "#FFFBEB",
        "border": "#FCD34D",
        "ink": "#78350F",
    },
    "neutral": {
        "label": "一般",
        "short_tag": "一般",
        "accent": "#475569",
        "tint": "#F1F5F9",
        "border": "#CBD5E1",
        "ink": "#1E293B",
    },
}


def _esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def _normalize_actor_entry(raw: Mapping[str, Any], fallback_key: str) -> Dict[str, str]:
    neutral = DEFAULT_ACTORS["neutral"]
    accent = str(raw.get("accent") or neutral["accent"])
    return {
        "label": str(raw.get("label") or fallback_key),
        "short_tag": str(raw.get("short_tag") or raw.get("label") or fallback_key),
        "accent": accent,
        "tint": str(raw.get("tint") or neutral["tint"]),
        "border": str(raw.get("border") or accent or neutral["border"]),
        "ink": str(raw.get("ink") or neutral["ink"]),
    }


def resolve_actor_tokens(
    actor_key: str,
    actors_map: Mapping[str, Mapping[str, Any]] | None = None,
) -> Dict[str, str]:
    """Resolve color and label tokens for an actor key with safe fallback."""
    if actors_map:
        if actor_key in actors_map:
            return _normalize_actor_entry(actors_map[actor_key], actor_key)
        for entry in actors_map.values():
            sub_accents = entry.get("sub_accents")
            if isinstance(sub_accents, Mapping) and actor_key in sub_accents:
                return _normalize_actor_entry(sub_accents[actor_key], actor_key)
    if actor_key in DEFAULT_ACTORS:
        return dict(DEFAULT_ACTORS[actor_key])
    return dict(DEFAULT_ACTORS["neutral"])


def render_actor_badge(
    actor_key: str,
    label: str | None = None,
    actors_map: Mapping[str, Mapping[str, Any]] | None = None,
) -> str:
    """Render a compact pill badge with colored dot for timeline cards and segments."""
    tok = resolve_actor_tokens(actor_key, actors_map)
    text = label if label is not None else tok["short_tag"]
    return (
        f'<span class="tl-actor-badge" '
        f'style="background:{tok["tint"]};color:{tok["ink"]};border-color:{tok["border"]};">'
        f'<span class="tl-actor-dot" style="background:{tok["accent"]};"></span>'
        f'{_esc(text)}</span>'
    )


def _render_tl_segments(
    segments: Sequence[Mapping[str, Any]],
    actors_map: Mapping[str, Mapping[str, Any]] | None = None,
) -> str:
    rows: List[str] = []
    for seg in segments:
        actor = str(seg.get("actor", "neutral"))
        tag = seg.get("tag")
        # Preserve inline formatting tags (e.g. <strong>, <em>) inside segment text.
        text_html = str(seg.get("text", ""))
        rows.append(
            f'<div class="seg-line">'
            f'<div class="seg-badge-wrap">{render_actor_badge(actor, tag, actors_map)}</div>'
            f'<div class="seg-text">{text_html}</div>'
            f'</div>'
        )
    return "".join(rows)


def _render_tl_card(
    card_data: Mapping[str, Any],
    year: str,
    chapter: str,
    weight: str | None,
    actors_map: Mapping[str, Mapping[str, Any]] | None = None,
) -> str:
    actor_key = str(card_data.get("actor", "primary"))
    tok = resolve_actor_tokens(actor_key, actors_map)
    title = _esc(card_data["title"])
    ch_span = f'<span class="tl-ch-pill">{_esc(chapter)}</span>' if chapter else ""

    if weight == "core":
        w_badge = '<span class="weight-tag core">核心轉折</span>'
    elif weight == "context":
        w_badge = '<span class="weight-tag">背景脈絡</span>'
    else:
        w_badge = ""

    segments = card_data.get("segments")
    if segments:
        content_html = f'<div>{_render_tl_segments(segments, actors_map)}</div>'
    else:
        content_html = f'<div class="tl-card-text">{card_data.get("body", "")}</div>'

    return (
        f'<div class="tl-card" style="border-color:{tok["border"]};border-top-color:{tok["accent"]};">'
        f'<div class="tl-card-head" style="background:{tok["tint"]};">'
        f'<span class="tl-year-pill" style="background:{tok["accent"]};">{_esc(year)}</span>'
        f'{render_actor_badge(actor_key, card_data.get("actor_label"), actors_map)}'
        f'{w_badge}'
        f'{ch_span}'
        f'</div>'
        f'<div class="tl-card-body">'
        f'<div class="tl-card-title" style="color:{tok["ink"]};">{title}</div>'
        f'{content_html}'
        f'</div>'
        f'</div>'
    )


def _single_branch_svg(side: str, tok: Mapping[str, str], weight: str | None) -> str:
    if weight == "context":
        stroke_w = "2.0"
        dash = 'stroke-dasharray="4,3"'
    elif weight == "core":
        stroke_w = "3.6"
        dash = ""
    else:
        stroke_w = "2.8"
        dash = ""

    if side == "right":
        branch_path = "M 40 21 C 54 21, 64 15, 80 15"
        dot_end = f'<circle cx="76" cy="15" r="2.7" fill="{tok["accent"]}"/>'
    else:
        branch_path = "M 40 21 C 26 21, 16 15, 0 15"
        dot_end = f'<circle cx="4" cy="15" r="2.7" fill="{tok["accent"]}"/>'

    return (
        f'<svg class="tl-branch-svg" viewBox="0 0 80 42" width="80" height="42" '
        f'xmlns="http://www.w3.org/2000/svg">'
        f'<path d="{branch_path}" fill="none" stroke="{tok["accent"]}" '
        f'stroke-width="{stroke_w}" {dash} stroke-linecap="round"/>'
        f'{dot_end}'
        f'<circle cx="40" cy="21" r="6.5" fill="{tok["accent"]}" stroke="#FFFFFF" stroke-width="2.4"/>'
        f'</svg>'
    )


def _clash_causal_svg(
    left_tok: Mapping[str, str],
    right_tok: Mapping[str, str],
    weight: str | None,
    causal: Mapping[str, Any] | None,
    spine_color: str,
    spine_dark: str,
) -> str:
    if weight == "context":
        stroke_w = "2.0"
        dash = 'stroke-dasharray="4,3"'
    elif weight == "core":
        stroke_w = "3.6"
        dash = ""
    else:
        stroke_w = "2.8"
        dash = ""

    c_color = str((causal or {}).get("color") or spine_color)
    direction = str((causal or {}).get("dir") or "both")
    seq = next(_TL_MARKER_SEQ)
    mid_l = f"tlArrL_{seq}"
    mid_r = f"tlArrR_{seq}"

    if direction == "right":
        causal_arrow = (
            f'<line x1="7" y1="47" x2="70" y2="47" stroke="{_esc(c_color)}" stroke-width="2.2" '
            f'stroke-dasharray="4,2.5" marker-end="url(#{mid_r})"/>'
        )
    elif direction == "left":
        causal_arrow = (
            f'<line x1="73" y1="47" x2="10" y2="47" stroke="{_esc(c_color)}" stroke-width="2.2" '
            f'stroke-dasharray="4,2.5" marker-end="url(#{mid_r})"/>'
        )
    else:
        causal_arrow = (
            f'<line x1="11" y1="47" x2="69" y2="47" stroke="{_esc(c_color)}" stroke-width="2.2" '
            f'stroke-dasharray="4,2.5" marker-start="url(#{mid_l})" marker-end="url(#{mid_r})"/>'
        )

    return (
        f'<svg class="tl-branch-svg" viewBox="0 0 80 58" width="80" height="58" '
        f'xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<marker id="{mid_r}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.2" markerHeight="5.2" orient="auto">'
        f'<path d="M 0 1 L 10 5 L 0 9 z" fill="{_esc(c_color)}"/>'
        f'</marker>'
        f'<marker id="{mid_l}" viewBox="0 0 10 10" refX="2" refY="5" markerWidth="5.2" markerHeight="5.2" orient="auto">'
        f'<path d="M 10 1 L 0 5 L 10 9 z" fill="{_esc(c_color)}"/>'
        f'</marker>'
        f'</defs>'
        f'<path d="M 40 20 C 26 20, 16 14, 0 14" fill="none" stroke="{left_tok["accent"]}" '
        f'stroke-width="{stroke_w}" {dash} stroke-linecap="round"/>'
        f'<circle cx="4" cy="14" r="2.7" fill="{left_tok["accent"]}"/>'
        f'<path d="M 40 20 C 54 20, 64 14, 80 14" fill="none" stroke="{right_tok["accent"]}" '
        f'stroke-width="{stroke_w}" {dash} stroke-linecap="round"/>'
        f'<circle cx="76" cy="14" r="2.7" fill="{right_tok["accent"]}"/>'
        f'<circle cx="40" cy="20" r="6.8" fill="{_esc(spine_dark)}" stroke="#FFFFFF" stroke-width="2.4"/>'
        f'<rect x="3" y="37" width="74" height="19" rx="5" fill="#FFFFFF" opacity="0.94"/>'
        f'{causal_arrow}'
        f'</svg>'
    )


def _temp_wash_html(temp: Mapping[str, Any] | None) -> str:
    if not temp:
        return ""
    l_pct = max(0.0, min(100.0, float(temp.get("leftPct", 0))))
    r_pct = max(0.0, min(100.0, float(temp.get("rightPct", 0))))
    return (
        f'<div class="temp-wash-left" style="width:calc(50% * {l_pct / 100.0:.3f});"></div>'
        f'<div class="temp-wash-right" style="width:calc(50% * {r_pct / 100.0:.3f});"></div>'
    )


def render_center_spine_timeline(
    items: Sequence[Mapping[str, Any]],
    legend_note: str | None = None,
    lane_headers: Tuple[str, str] | None = None,
    show_temp_legend: bool = True,
    actors_map: Mapping[str, Mapping[str, Any]] | None = None,
    spine_color: str = "#1B365D",
    spine_dark: str = "#0F2342",
) -> str:
    """Render an A4-print-safe B+ center-spine polarity timeline.

    Supported item schemas:
      - Era divider: `{"type": "era", "title": "..."}`
      - Single row: `{"kind": "single", "year": "...", "side": "left"|"right",
        "weight": "core"|"context"|"uniform"|None,
        "temp": {"leftPct": 0-100, "rightPct": 0-100, "label": "..."},
        "actor": "...", "actor_label": "...", "title": "...",
        "segments": [{"actor": "...", "tag": "...", "text": "..."}],
        "body": "...", "chapter": "...", "anchor": "..."}`
      - Clash row: `{"kind": "clash", "year": "...", "weight": ..., "temp": ...,
        "causal": {"dir": "left"|"right"|"both", "label": "...", "color": "..."},
        "left": {...}, "right": {...}, "chapter": "..."}`
    """
    chunks: List[str] = []
    has_temp = any(isinstance(it, Mapping) and it.get("temp") for it in items)
    has_weighted = any(
        isinstance(it, Mapping) and it.get("weight") in ("core", "context")
        for it in items
    )
    has_clash = any(
        isinstance(it, Mapping) and it.get("kind") == "clash" for it in items
    )

    if show_temp_legend and (has_temp or has_weighted or has_clash):
        parts: List[str] = []
        if has_temp:
            parts.append("綠帶延伸＝順風／有利比重；紅帶延伸＝逆風／施壓比重")
        if has_weighted:
            parts.append("枝條<strong>粗實線</strong>＝核心轉折、<strong>虛線</strong>＝背景脈絡")
        summary_line = "；".join(parts) if parts else "中心時間軸對照"

        right_chips: List[str] = []
        if has_temp:
            right_chips.extend(
                [
                    '<span style="color:#15803D;">■ 順風 / 有利</span>',
                    '<span style="color:#B91C1C;">■ 逆風 / 施壓</span>',
                ]
            )
        if has_clash:
            right_chips.append('<span style="color:#0F2342;">┄▶ 定向因果虛線</span>')

        chunks.append(
            f'<div class="temp-legend-bar">'
            f'<div><strong>B+ 圖解說明：</strong> {summary_line}。</div>'
            f'<div style="display:flex;gap:10px;font-weight:800;white-space:nowrap;">'
            f'{"".join(right_chips)}'
            f'</div>'
            f'</div>'
        )

    if legend_note:
        chunks.append(f'<div class="tl-legend-note">{legend_note}</div>')

    if lane_headers:
        left_hdr, right_hdr = lane_headers
        chunks.append(
            f'<div class="lane-header-bar">'
            f'<div class="lane-pill lane-pill-good">{_esc(left_hdr)}</div>'
            f'<div></div>'
            f'<div class="lane-pill lane-pill-bad">{_esc(right_hdr)}</div>'
            f'</div>'
        )

    row_chunks: List[str] = []
    for item in items:
        if item.get("type") == "era":
            row_chunks.append(
                f'<div class="tl-era">'
                f'<div class="tl-spine-bar"></div>'
                f'<span class="tl-era-pill">{_esc(item["title"])}</span>'
                f'</div>'
            )
            continue

        year = str(item["year"])
        chapter = str(item.get("chapter", ""))
        weight = item.get("weight")
        temp = item.get("temp")
        wash_html = _temp_wash_html(temp)
        kind = str(item.get("kind", "single"))

        if kind == "clash":
            left_data = item["left"]
            right_data = item["right"]
            l_tok = resolve_actor_tokens(str(left_data.get("actor", "primary")), actors_map)
            r_tok = resolve_actor_tokens(str(right_data.get("actor", "negative")), actors_map)
            left_card = _render_tl_card(left_data, year, chapter, weight, actors_map)
            right_card = _render_tl_card(right_data, year, chapter, weight, actors_map)
            causal = item.get("causal") or {}
            c_color = str(causal.get("color") or spine_color)
            c_label = _esc(causal.get("label", "雙向牽制"))
            spine_svg = _clash_causal_svg(
                l_tok, r_tok, weight, causal, spine_color, spine_dark
            )

            row_chunks.append(
                f'<div class="tl-row">'
                f'{wash_html}'
                f'<div class="tl-slot">{left_card}</div>'
                f'<div class="tl-spine">'
                f'<div class="tl-spine-bar"></div>'
                f'{spine_svg}'
                f'<div class="causal-pill-box" style="border-color:{_esc(c_color)};color:{_esc(c_color)};">{c_label}</div>'
                f'</div>'
                f'<div class="tl-slot">{right_card}</div>'
                f'</div>'
            )
            continue

        actor_key = str(item.get("actor", "primary"))
        tok = resolve_actor_tokens(actor_key, actors_map)
        side = str(item.get("side", "right"))
        anchor = str(item.get("anchor", ""))
        card_html = _render_tl_card(item, year, chapter, weight, actors_map)
        spine_svg = _single_branch_svg(side, tok, weight)

        anchor_html = f'<div class="tl-anchor">{_esc(anchor)}</div>' if anchor else ""
        temp_label = temp.get("label") if isinstance(temp, Mapping) else None
        temp_badge = (
            f'<div><span class="tl-temp-tag">{_esc(temp_label)}</span></div>'
            if temp_label
            else ""
        )
        side_note_cls = (
            "tl-side-note tl-note-right"
            if side == "right"
            else "tl-side-note tl-note-left"
        )
        side_note_html = (
            f'<div class="{side_note_cls}">'
            f'<div class="tl-side-yr" style="color:{tok["ink"]};">{_esc(year)}</div>'
            f'{anchor_html}'
            f'{temp_badge}'
            f'</div>'
        )

        left_col = side_note_html if side == "right" else card_html
        right_col = card_html if side == "right" else side_note_html

        row_chunks.append(
            f'<div class="tl-row">'
            f'{wash_html}'
            f'<div class="tl-slot">{left_col}</div>'
            f'<div class="tl-spine">'
            f'<div class="tl-spine-bar"></div>'
            f'{spine_svg}'
            f'</div>'
            f'<div class="tl-slot">{right_col}</div>'
            f'</div>'
        )

    chunks.append(
        f'<div class="center-timeline" '
        f'style="--tl-spine:{_esc(spine_color)};--tl-spine-dark:{_esc(spine_dark)};">'
        f'{"".join(row_chunks)}'
        f'</div>'
    )
    return "".join(chunks)


def render_serpentine_timeline(
    items: Sequence[Mapping[str, Any]],
    title: str = "單頁 S 型演進總覽",
    subtitle: str | None = None,
    row_size: int = 4,
    actors_map: Mapping[str, Mapping[str, Any]] | None = None,
    accent_color: str = "#1B365D",
) -> str:
    """Render a strict 1-page A4 G-type serpentine S-curve linear evolution timeline.

    Intended strictly for single-perspective / single-subject timelines (e.g., product
    evolution, SOP steps, biography, statute revisions). Multi-actor rivalries should
    use `render_center_spine_timeline` instead.
    """
    cols = max(2, min(5, int(row_size)))
    normalized: List[Dict[str, Any]] = []
    for idx, it in enumerate(items, start=1):
        entry = dict(it)
        entry.setdefault("n", idx)
        entry["year_disp"] = str(entry.get("year") or entry.get("yr") or "")
        normalized.append(entry)

    rows: List[List[Dict[str, Any]]] = [
        normalized[i : i + cols] for i in range(0, len(normalized), cols)
    ]

    def _card(it: Mapping[str, Any]) -> str:
        actor_key = str(it.get("actor", "primary"))
        tok = resolve_actor_tokens(actor_key, actors_map)
        badge_html = render_actor_badge(actor_key, it.get("actor_label"), actors_map)
        return (
            f'<div class="serp-card" style="border-color:{tok["border"]};border-top-color:{tok["accent"]};">'
            f'<div class="serp-card-top">'
            f'<span class="serp-num" style="background:{tok["accent"]};">{_esc(it["n"])}</span>'
            f'<span class="serp-yr" style="color:{tok["ink"]};">{_esc(it["year_disp"])}</span>'
            f'{badge_html}'
            f'</div>'
            f'<div class="serp-title">{_esc(it["title"])}</div>'
            f'<div class="serp-desc">{it.get("desc", "")}</div>'
            f'</div>'
        )

    body_parts: List[str] = []
    for r_idx, chunk in enumerate(rows):
        is_rtl = r_idx % 2 == 1
        ordered = list(reversed(chunk)) if is_rtl else chunk
        cards_html = "".join(_card(it) for it in ordered)
        body_parts.append(
            f'<div class="serp-grid-row" style="grid-template-columns:repeat({cols}, minmax(0, 1fr));">'
            f'{cards_html}'
            f'</div>'
        )
        if r_idx < len(rows) - 1:
            end_n = chunk[-1]["n"]
            next_n = rows[r_idx + 1][0]["n"]
            seq = next(_SERP_MARKER_SEQ)
            mid = f"serpArr_{seq}"
            if not is_rtl:
                turn_cls = "serp-turn right"
                path_d = "M 20 4 L 118 4 C 138 4, 138 28, 118 28 L 28 28"
                text_x = "72"
            else:
                turn_cls = "serp-turn left"
                path_d = "M 140 4 L 42 4 C 22 4, 22 28, 42 28 L 132 28"
                text_x = "88"
            body_parts.append(
                f'<div class="{turn_cls}">'
                f'<svg width="160" height="32" viewBox="0 0 160 32" xmlns="http://www.w3.org/2000/svg">'
                f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
                f'<path d="M 0 1 L 10 5 L 0 9 z" fill="{_esc(accent_color)}"/>'
                f'</marker></defs>'
                f'<path d="{path_d}" fill="none" stroke="{_esc(accent_color)}" stroke-width="2.4" marker-end="url(#{mid})"/>'
                f'<text x="{text_x}" y="19" text-anchor="middle" fill="{_esc(accent_color)}" font-size="9.5" font-weight="800">'
                f'折返推進（第 {_esc(end_n)} → {_esc(next_n)} 步）</text>'
                f'</svg>'
                f'</div>'
            )

    sub_text = subtitle or "閱讀動線：依序左→右，換列後 S 型折返延續"
    return (
        f'<div class="serp-wrap" style="--tl-spine:{_esc(accent_color)};">'
        f'<div class="serp-head">'
        f'<div><strong class="serp-head-title">{_esc(title)}</strong>'
        f'<span class="serp-head-sub">{_esc(sub_text)}</span></div>'
        f'<span class="tl-ch-pill">單頁濃縮總覽</span>'
        f'</div>'
        f'{"".join(body_parts)}'
        f'</div>'
    )


def render_horizontal_ribbon(
    stages: Sequence[Mapping[str, Any]],
    actors_map: Mapping[str, Mapping[str, Any]] | None = None,
) -> str:
    """Render a compact 3-5 step horizontal stage ribbon."""
    items_html: List[str] = []
    for idx, st in enumerate(stages):
        tok = resolve_actor_tokens(str(st.get("actor", "primary")), actors_map)
        if idx > 0:
            items_html.append('<div class="h-arrow">→</div>')
        items_html.append(
            f'<div class="h-step" style="border-top:3.5px solid {tok["accent"]};">'
            f'<div class="h-period" style="color:{tok["ink"]};">{_esc(st["period"])}</div>'
            f'<div class="h-title">{_esc(st["title"])}</div>'
            f'<div class="h-desc">{_esc(st["desc"])}</div>'
            f'</div>'
        )
    return f'<div class="h-ribbon">{"".join(items_html)}</div>'


def build_timeline_css(theme_tokens: Mapping[str, str] | None = None) -> str:
    """Generate A4 Print-CSS for B+ center-spine, G serpentine, and horizontal ribbon."""
    t = theme_tokens or {}
    ink_pri = t.get("ink_primary", "#1E293B")
    ink_sec = t.get("ink_secondary", "#334155")
    ink_muted = t.get("ink_muted", "#64748B")
    border_c = t.get("border_card", "#CBD5E1")
    navy = "#1B365D"
    navy_dark = "#0F2342"

    return f"""
/* Format B Timeline Components (timeline_renderer.py) */
.tl-actor-badge {{
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 1px 6.5px;
  border-radius: 999px;
  border: 1px solid {border_c};
  font-size: 7.9pt;
  font-weight: 700;
  line-height: 1.4;
  white-space: nowrap;
  vertical-align: middle;
}}
.tl-actor-dot {{
  display: inline-block;
  width: 5.5px;
  height: 5.5px;
  border-radius: 50%;
  flex-shrink: 0;
}}
.center-timeline {{
  --tl-spine: {navy};
  --tl-spine-dark: {navy_dark};
  margin: 4px 0 14px 0;
  border-radius: 8px;
  overflow: hidden;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.tl-legend-note {{
  font-size: 9.0pt;
  color: {ink_sec};
  background: #F8FAFC;
  border: 1px solid {border_c};
  border-radius: 6px;
  padding: 6px 10px;
  margin-bottom: 6px;
}}
.temp-legend-bar {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  background: #F8FAFC;
  border: 1px solid {border_c};
  border-radius: 6px;
  padding: 5.5px 10px;
  margin-bottom: 6px;
  font-size: 8.4pt;
  color: {ink_sec};
  break-inside: avoid;
  page-break-inside: avoid;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.lane-header-bar {{
  display: grid;
  grid-template-columns: minmax(0, 1fr) 80px minmax(0, 1fr);
  align-items: center;
  margin-bottom: 6px;
  break-after: avoid;
  page-break-after: avoid;
}}
.lane-pill {{
  text-align: center;
  font-size: 8.8pt;
  font-weight: 800;
  padding: 5px 8px;
  border-radius: 7px;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.lane-pill-good {{
  background: #F0FDF4;
  color: #14532D;
  border: 1.4px solid #86EFAC;
}}
.lane-pill-bad {{
  background: #FEF2F2;
  color: #7F1D1D;
  border: 1.4px solid #FCA5A5;
}}
.tl-era {{
  position: relative;
  text-align: center;
  padding: 9px 0 7px 0;
  margin: 0;
  break-inside: avoid;
  page-break-inside: avoid;
  break-after: avoid;
  page-break-after: avoid;
}}
.tl-era-pill {{
  position: relative;
  z-index: 3;
  display: inline-block;
  background: var(--tl-spine, {navy});
  color: #FFFFFF;
  font-size: 9.2pt;
  font-weight: 800;
  padding: 3.5px 14px;
  border-radius: 999px;
  border: 2px solid #FFFFFF;
  box-shadow: 0 1px 2px rgba(15, 35, 66, 0.14);
  letter-spacing: 0.03em;
}}
.tl-row {{
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 80px minmax(0, 1fr);
  align-items: stretch;
  margin: 0;
  padding: 0;
  break-inside: avoid;
  page-break-inside: avoid;
}}
.temp-wash-left {{
  position: absolute;
  top: 0;
  bottom: 0;
  right: 50%;
  z-index: 0;
  pointer-events: none;
  background: linear-gradient(to left, rgba(22, 163, 74, 0.18), rgba(22, 163, 74, 0.03));
  border-bottom: 1px solid rgba(255, 255, 255, 0.7);
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.temp-wash-right {{
  position: absolute;
  top: 0;
  bottom: 0;
  left: 50%;
  z-index: 0;
  pointer-events: none;
  background: linear-gradient(to right, rgba(220, 38, 38, 0.18), rgba(220, 38, 38, 0.03));
  border-bottom: 1px solid rgba(255, 255, 255, 0.7);
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.tl-slot {{
  position: relative;
  z-index: 2;
  padding: 5px 0 9px 0;
  min-width: 0;
}}
.tl-spine {{
  position: relative;
  z-index: 2;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-start;
  padding-top: 10px;
}}
.tl-spine-bar {{
  position: absolute;
  top: 0;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 3px;
  background: var(--tl-spine, {navy});
  z-index: 1;
}}
.center-timeline > .tl-era:first-child .tl-spine-bar {{
  top: 50%;
}}
.center-timeline > .tl-row:last-child .tl-spine-bar {{
  bottom: auto;
  height: 31px;
}}
.tl-branch-svg {{
  position: relative;
  z-index: 2;
  display: block;
  flex-shrink: 0;
}}
.tl-card {{
  border: 1.5px solid {border_c};
  border-top-width: 3.5px;
  border-radius: 9px;
  background: #FFFFFF;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
}}
.tl-card-head {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px;
  padding: 4.5px 8px;
  border-bottom: 1px solid #E2E8F0;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.tl-year-pill {{
  display: inline-block;
  color: #FFFFFF;
  font-size: 8.4pt;
  font-weight: 800;
  padding: 1px 6.5px;
  border-radius: 4px;
  white-space: nowrap;
}}
.tl-ch-pill {{
  margin-left: auto;
  font-size: 7.7pt;
  font-weight: 700;
  color: #475569;
  background: rgba(255, 255, 255, 0.88);
  border: 1px solid {border_c};
  border-radius: 4px;
  padding: 0.5px 4.5px;
  white-space: nowrap;
}}
.weight-tag {{
  font-size: 7.6pt;
  font-weight: 800;
  padding: 0.5px 5px;
  border-radius: 4px;
  border: 1px solid {border_c};
  background: #FFFFFF;
  color: {ink_sec};
  white-space: nowrap;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.weight-tag.core {{
  background: #FEF3C7;
  border-color: #F59E0B;
  color: #92400E;
}}
.tl-card-body {{
  padding: 6.5px 9px 7.5px 9px;
}}
.tl-card-title {{
  font-size: 9.9pt;
  font-weight: 800;
  line-height: 1.38;
  margin-bottom: 5px;
}}
.tl-card-text {{
  font-size: 9.3pt;
  line-height: 1.52;
  color: {ink_pri};
}}
.seg-line {{
  display: flex;
  align-items: flex-start;
  gap: 5px;
  margin-bottom: 4.5px;
}}
.seg-line:last-child {{
  margin-bottom: 0;
}}
.seg-badge-wrap {{
  flex-shrink: 0;
  padding-top: 1px;
}}
.seg-text {{
  flex: 1;
  min-width: 0;
  font-size: 9.3pt;
  line-height: 1.52;
  color: {ink_pri};
}}
.tl-side-note {{
  padding-top: 16px;
}}
.tl-note-right {{
  text-align: right;
  padding-right: 6px;
}}
.tl-note-left {{
  text-align: left;
  padding-left: 6px;
}}
.tl-side-yr {{
  font-size: 10.0pt;
  font-weight: 800;
  line-height: 1.3;
}}
.tl-anchor {{
  font-size: 8.5pt;
  color: {ink_muted};
  line-height: 1.4;
  margin-top: 2px;
}}
.tl-temp-tag {{
  display: inline-block;
  margin-top: 4px;
  font-size: 7.8pt;
  font-weight: 800;
  padding: 1px 6px;
  border-radius: 4px;
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid {border_c};
  color: {ink_sec};
}}
.causal-pill-box {{
  position: relative;
  z-index: 3;
  margin-top: 2px;
  background: #FFFFFF;
  border: 1.3px solid;
  border-radius: 5px;
  padding: 1.5px 3.5px;
  font-size: 7.6pt;
  font-weight: 800;
  text-align: center;
  line-height: 1.22;
  max-width: 76px;
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.08);
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}

/* G One-Page Serpentine S-Curve Timeline */
.serp-wrap {{
  border: 1.4px solid {border_c};
  border-radius: 9px;
  background: #FFFFFF;
  padding: 10px 12px;
  margin: 8px 0 12px 0;
  break-inside: avoid;
  page-break-inside: avoid;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.serp-head {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  padding-bottom: 5px;
  border-bottom: 2px solid var(--tl-spine, {navy});
}}
.serp-head-title {{
  font-size: 10.4pt;
  color: {navy_dark};
}}
.serp-head-sub {{
  font-size: 8.4pt;
  color: {ink_muted};
  margin-left: 8px;
}}
.serp-grid-row {{
  display: grid;
  gap: 8px;
  align-items: stretch;
}}
.serp-card {{
  border: 1.3px solid {border_c};
  border-top-width: 3px;
  border-radius: 7px;
  background: #FFFFFF;
  padding: 6px 7.5px;
  min-width: 0;
}}
.serp-card-top {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 3px;
  margin-bottom: 3.5px;
}}
.serp-num {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  color: #FFFFFF;
  font-size: 7.8pt;
  font-weight: 800;
  flex-shrink: 0;
}}
.serp-yr {{
  font-size: 8.2pt;
  font-weight: 800;
  white-space: nowrap;
}}
.serp-title {{
  font-size: 9.0pt;
  font-weight: 800;
  color: {navy_dark};
  line-height: 1.32;
  margin-bottom: 2.5px;
}}
.serp-desc {{
  font-size: 8.3pt;
  line-height: 1.42;
  color: {ink_sec};
}}
.serp-turn {{
  display: flex;
  align-items: center;
  padding: 2px 0;
}}
.serp-turn.right {{
  justify-content: flex-end;
  padding-right: 11%;
}}
.serp-turn.left {{
  justify-content: flex-start;
  padding-left: 11%;
}}

/* Horizontal Stage Ribbon */
.h-ribbon {{
  display: flex;
  align-items: stretch;
  gap: 6px;
  margin: 8px 0 12px 0;
  break-inside: avoid;
  page-break-inside: avoid;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.h-step {{
  flex: 1 1 0;
  min-width: 0;
  background: #FFFFFF;
  border: 1.2px solid {border_c};
  border-radius: 7px;
  padding: 6.5px 8px;
}}
.h-period {{
  font-size: 8.2pt;
  font-weight: 800;
  margin-bottom: 2px;
}}
.h-title {{
  font-size: 9.2pt;
  font-weight: 800;
  color: {ink_pri};
  line-height: 1.32;
  margin-bottom: 3px;
}}
.h-desc {{
  font-size: 8.4pt;
  line-height: 1.44;
  color: {ink_sec};
}}
.h-arrow {{
  display: flex;
  align-items: center;
  color: {ink_muted};
  font-size: 10pt;
  font-weight: 800;
  flex-shrink: 0;
}}
""".strip()
