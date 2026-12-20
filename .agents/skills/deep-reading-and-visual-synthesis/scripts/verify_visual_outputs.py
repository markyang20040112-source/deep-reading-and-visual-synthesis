"""
verify_visual_outputs.py
Automated Visual Verification, Option C 3-Tier Internal QA & Hygiene Cleanup Engine for Phase 2 Step 4/5.
Renders .pdf pages and .pptx slides (full deck or single-slide `slide_indices` partial re-render)
into temporary high-DPI .png images, builds `4×4` deck rhythm contact sheets and `1920×1080` HD `2×2` QA grids,
verifies Medium articles (`--verify-medium`), PPTX two-track structure/typography/collision/fidelity (`--verify-pptx`),
Format E dashboard bundles (`--verify-dashboard`), and session color registries (`--verify-colors`),
and cleans up all temporary preview / QA grid artifacts so `02_outputs/` remains 100% clean.

Provides:
- render_pdf_to_pngs(pdf_path, out_dir=None, dpi=180, page_indices=None) -> List[str]
- render_pptx_to_pngs(pptx_path, out_dir=None, width_px=1920, height_px=1080, dpi=None, slide_indices=None) -> List[str]
- build_pptx_contact_sheet(png_paths, out_path, cols=4, rows=4, ...) -> str
- build_pptx_qa_grids(png_paths, out_dir, ...) -> List[str]
- cleanup_preview_artifacts(target_dir) -> List[str]
- verify_medium_article_words(md_path_or_text, min_body_words=None, max_body_words=None, min_charts=None, max_charts=None, require_hr_footer=False, exact_numbers=False) -> dict
- verify_pptx_structure(pptx_path, min_font_pt=None, profile="reading", spec_lock_path=None, ...) -> dict
- verify_dashboard_bundle(dashboard_dir) -> dict
- verify_color_registry(session_dir) -> dict
- verify_source_citations(md_path_or_text, sources_ledger_path) -> dict
- check_matplotlib_text_collisions(fig, shrink_pt=1.5, print_report=True) -> dict
- check_diverging_bar_balance(fig, ax=None, center=0.0, max_left_margin=0.38, max_center_offset=0.16, print_report=True) -> dict
- CLI:
  python verify_visual_outputs.py --input <file.pdf|file.pptx> [--out-dir <dir>] [--slides 1,4] [--qa-grids]
  python verify_visual_outputs.py --verify-medium <02_medium_article.md> [--min-words N] [--max-words M] [--require-footer] [--exact-numbers]
  python verify_visual_outputs.py --verify-citations <doc.md> --sources-ledger <00_sources_and_citations.md>
  python verify_visual_outputs.py --verify-pptx <deck.pptx> [--min-font-pt 16.0] [--spec-lock <02c_slide_spec_lock.json>]
  python verify_visual_outputs.py --verify-dashboard <dashboard_dir>
  python verify_visual_outputs.py --cleanup <02_outputs_dir>
"""


import argparse
import os
import re
import shutil
import subprocess
import sys
from contextlib import suppress
from pathlib import Path

from pptx_engine.qa import (  # noqa: F401
    PREVIEW_PREFIX,
    QA_CONTACT_PREFIX,
    QA_GRID_PREFIX,
    render_pptx_to_pngs,
    build_pptx_contact_sheet,
    build_pptx_qa_grids,
    verify_pptx_structure,
    _DRAFT_PLACEHOLDER_RE,
    _SLIDE_NUM_RE,
    _load_slide_engine_module,
    _normalize_one_based_indices,
    _extract_slide_badge_label,
    _load_qa_badge_font,
    _paste_slide_tile,
    _shape_has_visible_border,
    _iter_slide_shapes,
    _estimate_union_area_sq_in,
    _rgb_luminance,
    _slide_has_dark_background,
    _shape_has_omml,
    _shape_is_rounded_rect,
    _build_paragraph_measure_input,
    _inspect_embedded_image_quality,
    _parse_spec_lock_metadata,
)

def render_pdf_to_pngs(
    pdf_path: str,
    out_dir: str | None = None,
    dpi: int = 180,
    page_indices: int | list[int] | tuple[int, ...] | set[int] | None = None,
) -> list[str]:
    """
    Render pages of a PDF file into temporary PNG images (`_preview_<stem>_p01.png`, ...)
    using PyMuPDF (`fitz`) or Windows native WinRT `Windows.Data.Pdf.PdfDocument` fallback.
    Supports optional 1-based `page_indices` subset rendering.
    """
    src = Path(pdf_path).resolve()
    if not src.exists():
        raise FileNotFoundError(f"PDF file not found: {src}")
    dest_dir = Path(out_dir).resolve() if out_dir else src.parent
    dest_dir.mkdir(parents=True, exist_ok=True)

    target_pages = _normalize_one_based_indices(page_indices, param_name="page_indices")
    if target_pages is not None and len(target_pages) == 0:
        return []

    generated: list[str] = []
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(str(src))
        try:
            page_count = len(doc)
            if target_pages is not None:
                _normalize_one_based_indices(target_pages, max_count=page_count, param_name="page_indices")
                pages_to_render = target_pages
            else:
                pages_to_render = list(range(1, page_count + 1))

            zoom = float(dpi) / 72.0
            mat = fitz.Matrix(zoom, zoom)
            for idx in pages_to_render:
                page = doc[idx - 1]
                pix = page.get_pixmap(matrix=mat, alpha=False)
                out_png = dest_dir / f"{PREVIEW_PREFIX}{src.stem}_p{idx:02d}.png"
                pix.save(str(out_png))
                generated.append(str(out_png))
        finally:
            doc.close()
        return generated
    except ImportError:
        pass

    # Fallback on Windows: Built-in WinRT Windows.Data.Pdf.PdfDocument via PowerShell
    if os.name == "nt":
        scale = max(1.0, float(dpi) / 72.0)
        env = os.environ.copy()
        env["VERIFY_SRC_PATH"] = str(src)
        env["VERIFY_DEST_DIR"] = str(dest_dir)
        env["VERIFY_FILE_PREFIX"] = f"{PREVIEW_PREFIX}{src.stem}_p"
        env["VERIFY_PAGE_INDICES"] = ",".join(str(i) for i in target_pages) if target_pages is not None else ""
        ps_script = f"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime]
$null = [Windows.Data.Pdf.PdfDocument, Windows.Data.Pdf, ContentType=WindowsRuntime]
$null = [Windows.Data.Pdf.PdfPageRenderOptions, Windows.Data.Pdf, ContentType=WindowsRuntime]
$null = [Windows.Storage.Streams.InMemoryRandomAccessStream, Windows.Storage.Streams, ContentType=WindowsRuntime]

$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {{
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
}})[0]

function Await($WinRtTask, $ResultType) {{
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    return $netTask.Result
}}

function AwaitAction($WinRtAction) {{
    $asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {{
        $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction'
    }})[0]
    $netTask = $asTask.Invoke($null, @($WinRtAction))
    $netTask.Wait(-1) | Out-Null
}}

$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($env:VERIFY_SRC_PATH)) ([Windows.Storage.StorageFile])
$pdf = Await ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($file)) ([Windows.Data.Pdf.PdfDocument])
$count = [int]$pdf.PageCount
if ($env:VERIFY_PAGE_INDICES) {{
    $targetPages = $env:VERIFY_PAGE_INDICES.Split(',') | ForEach-Object {{ [int]$_.Trim() }}
}} else {{
    $targetPages = 1..$count
}}
foreach ($pNo in $targetPages) {{
    if ($pNo -lt 1 -or $pNo -gt $count) {{
        throw "Page index $pNo out of range (1..$count)"
    }}
    $page = $pdf.GetPage([uint32]($pNo - 1))
    $opts = New-Object Windows.Data.Pdf.PdfPageRenderOptions
    $opts.DestinationWidth = [uint32]([Math]::Round($page.Size.Width * {scale:.3f}))
    $opts.DestinationHeight = [uint32]([Math]::Round($page.Size.Height * {scale:.3f}))
    $pageNum = $pNo.ToString('00')
    $outPath = Join-Path $env:VERIFY_DEST_DIR ($env:VERIFY_FILE_PREFIX + $pageNum + '.png')
    $stream = New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
    AwaitAction ($page.RenderToStreamAsync($stream, $opts))
    $reader = New-Object Windows.Storage.Streams.DataReader($stream.GetInputStreamAt(0))
    $len = [uint32]$stream.Size
    $null = Await ($reader.LoadAsync($len)) ([uint32])
    $bytes = New-Object byte[] $len
    $reader.ReadBytes($bytes)
    [System.IO.File]::WriteAllBytes($outPath, $bytes)
    $reader.Dispose()
    $stream.Dispose()
    $page.Dispose()
    Write-Output $outPath
}}
"""
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=120,
            check=False,
        )
        for line in (res.stdout or "").splitlines():
            p = line.strip()
            if p and os.path.exists(p):
                generated.append(p)
        if generated:
            return generated

    raise RuntimeError(
        "Unable to rasterize PDF pages to PNG (neither PyMuPDF `fitz` nor Windows WinRT PdfDocument succeeded)."
    )


def cleanup_preview_artifacts(target_dir: str) -> list[str]:
    """
    Remove all temporary verification and compilation artifacts in `target_dir`:
    - `_preview_*.png`, `_preview_*.pdf`, `slide_*.png`, `page_*.png`, `test_*.png`
    - `_qa_contact_*.png`, `_qa_grid_*.png` (Option C contact sheets & 2x2 QA grids)
    - `_tmp_*.html`, `temp_*.html`, `*.tmp.html`
    - Duplicate `.jpg` / `.jpeg` files when a lossless `.png` exists
    Returns list of deleted file paths.
    """
    d = Path(target_dir).resolve()
    if not d.exists() or not d.is_dir():
        return []

    patterns = [
        f"{PREVIEW_PREFIX}*.png",
        f"{PREVIEW_PREFIX}*.pdf",
        f"{QA_CONTACT_PREFIX}*.png",
        f"{QA_GRID_PREFIX}*.png",
        "slide_*.png",
        "page_*.png",
        "test_*.png",
        "_tmp_*.html",
        "temp_*.html",
        "*.tmp.html",
    ]
    removed: list[str] = []
    for pat in patterns:
        for fpath in d.glob(pat):
            if fpath.is_file():
                try:
                    fpath.unlink()
                    removed.append(str(fpath))
                except OSError:
                    pass

    # Also remove duplicate .jpg/.jpeg when matching .png is present
    for jpg_file in list(d.glob("*.jpg")) + list(d.glob("*.jpeg")):
        matching_png = jpg_file.with_suffix(".png")
        if matching_png.exists():
            try:
                jpg_file.unlink()
                removed.append(str(jpg_file))
            except OSError:
                pass

    return removed


def _count_cjk_and_words(markdown_segment: str) -> int:
    """
    Count words in a Traditional Chinese + English Markdown segment (matching Google Docs / MS Word convention):
    - Replaces `![alt](url)` with `alt` (preserving image captions while stripping file paths).
    - Replaces `[text](url)` with `text` (preserving link text while stripping raw URLs).
    - Counts each CJK character (and CJK punctuation) + each contiguous ASCII alphanumeric/number token.
    """
    import re
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", markdown_segment)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", "", text)
    # Strip markdown structural markers (#, >, *, `, ~, -, |)
    text = re.sub(r"(?m)^\s*[#>*-]+\s*", "", text)
    text = re.sub(r"[*_`~]", "", text)
    cjk_chars = re.findall(r"[\u4e00-\u9fff\u3400-\u4dbf\u3000-\u303f\uff00-\uffef]", text)
    ascii_words = re.findall(r"[A-Za-z0-9]+(?:[.\-%/][A-Za-z0-9]+)*", text)
    return len(cjk_chars) + len(ascii_words)


def _detect_medium_precision_hits(body_md: str) -> list[str]:
    """Find decimal percentages/amounts or unrounded comma-separated amounts in Medium prose."""
    prose = re.sub(r"```.*?```", "", body_md, flags=re.DOTALL)
    prose = re.sub(r"`[^`\n]+`", "", prose)
    prose = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", prose)
    prose = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", prose)
    prose = re.sub(r"https?://\S+", "", prose)

    hits: list[str] = []
    seen: set[str] = set()

    def _push(tok: str) -> None:
        clean = re.sub(r"\s+", "", tok)
        if clean and clean not in seen:
            seen.add(clean)
            hits.append(tok.strip())

    for m in re.finditer(r"\b\d{1,3}(?:,\d{3})*\.\d{2,}\s*%", prose):
        _push(m.group(0))
    for m in re.finditer(r"\b\d+(?:,\d{3})*\.\d{2,}\s*(?:元|萬元|億元|兆元)", prose):
        _push(m.group(0))
    for m in re.finditer(r"\b\d{1,3}(?:,\d{3})+\s*(?:元|萬元|億元)", prose):
        digits_only = re.sub(r"\D", "", m.group(0))
        if len(digits_only) >= 4 and not digits_only.endswith("00"):
            _push(m.group(0))
    return hits[:8]


def verify_medium_article_words(
    md_path_or_text: str,
    min_body_words: int | None = None,
    max_body_words: int | None = None,
    min_charts: int | None = None,
    max_charts: int | None = None,
    require_hr_footer: bool = False,
    exact_numbers: bool = False,
) -> dict:
    """
    Verify a Format B Medium / web native Markdown article (`02_medium_article.md`):
    1. Splits body text from the trailing `---` official reference source / endnote block.
    2. Computes `body_words` (excluding the `---` footer block) and `total_words` (including it).
    3. Optionally verifies `min_body_words <= body_words <= max_body_words` only when user bounds are given.
    4. Verifies 100% Medium-native syntax (zero `<div`, `.card-grid-2`, `<table`, `<figure`, or Markdown tables).
    5. Optionally checks chart count (`![...](...)`) against `min_charts` / `max_charts` when specified.
    6. Verifies the source declaration does NOT falsely cite `資料說明書` as the official data source.
    7. When `exact_numbers=False` (default intuitive rounding mode), emits non-blocking precision warnings
       if prose still contains two-decimal percentages/amounts or unrounded multi-thousand exact amounts.
    Returns a dict with `passed`, `body_words`, `footer_words`, `total_words`, `chart_count`,
    `precision_warnings`, `issues`, `warnings`, and `stats_line`.
    """
    p = Path(md_path_or_text)
    if p.exists() and p.is_file():
        raw_text = p.read_text(encoding="utf-8")
    else:
        raw_text = str(md_path_or_text)

    # Remove existing word-count summary line so re-runs are idempotent
    cleaned_text = re.sub(r"(?m)^>?\s*📊\s*字數統計：.*$", "", raw_text).strip()

    # Split at the horizontal rule `---` separating body from official source / endnote block
    hr_parts = re.split(r"(?m)^\s*---\s*$", cleaned_text)
    if len(hr_parts) >= 2:
        body_md = "\n---\n".join(hr_parts[:-1]).strip()
        footer_md = hr_parts[-1].strip()
        has_hr_footer = True
    else:
        body_md = cleaned_text
        footer_md = ""
        has_hr_footer = False

    body_words = _count_cjk_and_words(body_md)
    footer_words = _count_cjk_and_words(footer_md)
    total_words = body_words + footer_words

    issues: list[str] = []
    warnings: list[str] = []
    precision_hits: list[str] = []

    if not exact_numbers:
        precision_hits = _detect_medium_precision_hits(body_md)
        if precision_hits:
            warnings.append(
                f"正文數字精度提醒（直覺約數模式）：正文出現未約數數字（{', '.join(precision_hits[:5])}），"
                "建議改寫為直覺概數並將精確小數留給圖表；若刻意選擇「精確實數」模式，可加 --exact-numbers 關閉提醒。"
            )

    if not has_hr_footer:
        msg = "未偵測到文末 `---` 水平分隔線與「註／參考資料來源」附註區塊（若本文有引用資料或須說明統計口徑，請補上）。"
        if require_hr_footer:
            issues.append(msg)
        else:
            warnings.append(msg)

    if min_body_words is not None and body_words < min_body_words:
        issues.append(f"正文字數 ({body_words} 字) 低於使用者指定下限 ({min_body_words} 字)！")
    if max_body_words is not None and body_words > max_body_words:
        issues.append(f"正文字數 ({body_words} 字) 超過使用者指定上限 ({max_body_words} 字)！")

    if re.search(r"<(div|table|figure)\b|\.card-grid-2", cleaned_text, re.IGNORECASE):
        issues.append("偵測到 Medium 不支援之自訂 HTML 標籤 (`<div>` / `<table>` / `<figure>` / `.card-grid-2`)。")
    if re.search(r"(?m)^\s*\|.*\|.*\n\s*\|\s*[-:]+", body_md):
        issues.append("偵測到 Medium 不支援之 Markdown 表格 (`|---|`)。")

    charts = re.findall(r"!\[[^\]]*\]\([^)]+\)", body_md)
    chart_count = len(charts)
    if min_charts is not None and chart_count < min_charts:
        issues.append(f"圖表數量 ({chart_count} 張) 低於指定下限 ({min_charts} 張)。")
    if max_charts is not None and chart_count > max_charts:
        issues.append(f"圖表數量 ({chart_count} 張) 超過指定上限 ({max_charts} 張)。")

    if footer_md and re.search(r"(資料來源|數據來源|取自)\s*[：:]\s*[^\n]*資料說明書", footer_md):
        issues.append("嚴禁將使用者自己生成的『資料說明書』寫成官方資料來源！必須填寫原始公開資料集之發布機關與名稱。")

    if min_body_words is not None and max_body_words is not None:
        in_range = min_body_words <= body_words <= max_body_words
        status_str = (
            f"{'符合' if in_range else '未符'} {min_body_words:,}–{max_body_words:,} 字規範"
        )
    elif min_body_words is not None:
        status_str = (
            f"{'符合' if body_words >= min_body_words else '低於'} >= {min_body_words:,} 字下限"
        )
    elif max_body_words is not None:
        status_str = (
            f"{'符合' if body_words <= max_body_words else '超過'} <= {max_body_words:,} 字上限"
        )
    else:
        status_str = "未設字數上下限，請依 03_qa.md 檢核冗餘字數"

    stats_line = (
        f"📊 字數統計：正文共 {body_words} 字（不含文末註與來源，{status_str}；"
        f"若含文末共 {total_words} 字）。"
    )
    return {
        "passed": len(issues) == 0,
        "body_words": body_words,
        "footer_words": footer_words,
        "total_words": total_words,
        "chart_count": chart_count,
        "precision_warnings": precision_hits,
        "issues": issues,
        "warnings": warnings,
        "stats_line": stats_line,
    }


def _extract_md_section(text: str, section_num: int) -> str:
    """Return markdown body belonging to `## <section_num>. ...` up to the next `## ` heading."""
    import re

    m = re.search(rf"^##\s+{section_num}\.\s.*$", text, re.MULTILINE)
    if not m:
        return ""
    rest = text[m.end():]
    nxt = re.search(r"^##\s+", rest, re.MULTILINE)
    return rest[:nxt.start()] if nxt else rest


def _extract_table_component_ids(section_text: str) -> list[str]:
    """Extract Component IDs (e.g., A1, B2, C1, D2) from the first column of markdown tables."""
    import re

    ids: list[str] = []
    seen: set[str] = set()
    for line in section_text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if not cells:
            continue
        first = cells[0]
        if set(first.replace(":", "").replace("-", "").strip()) == set() and "-" in first:
            continue
        m = re.search(r"`([A-Za-z][A-Za-z0-9_-]*)`", first)
        if m:
            cid = m.group(1)
            if cid not in seen:
                seen.add(cid)
                ids.append(cid)
    return ids


def verify_dashboard_spec(spec_md_path: str) -> dict:
    """
    Verify a Format E 10-section `02e_dashboard_spec.md`:
    1. Sections `## 0.` through `## 10.` all exist.
    2. Zero unresolved placeholders (`[待使用者明示拍板]`, `[待確認分枝細節]`, `[待確認]`, `TBD`, `TODO`).
    3. Section 4 Component IDs and Section 6 Interaction Matrix Component IDs match 1:1.
    4. Section 6 contains explicit reaction keywords (`Filter`/`Highlight`/`Unchanged` or `重算`/`標亮`/`不動`).
    5. Section 3 does not actively propose summing non-additive user counts.
    """
    import re

    p = Path(spec_md_path).resolve()
    if not p.is_file():
        raise FileNotFoundError(f"Dashboard spec not found: {p}")

    text = p.read_text(encoding="utf-8", errors="replace")
    issues: list[str] = []
    warnings: list[str] = []

    missing_sections = [
        i for i in range(0, 11) if not re.search(rf"^##\s+{i}\.\s", text, re.MULTILINE)
    ]
    if missing_sections:
        issues.append(f"規格書缺少必要章節：{', '.join(f'## {i}.' for i in missing_sections)}")

    placeholders = (
        "[待使用者明示拍板]",
        "[待確認分枝細節]",
        "[待確認]",
    )
    for ph in placeholders:
        if ph in text:
            issues.append(f"規格書殘留未拍板佔位符：`{ph}`")
    for token in re.findall(r"\b(?:TBD|TODO)\b", text):
        issues.append(f"規格書殘留未完成標記：`{token}`")
        break

    sec4 = _extract_md_section(text, 4)
    sec6 = _extract_md_section(text, 6)
    comp_ids = _extract_table_component_ids(sec4)
    matrix_ids = _extract_table_component_ids(sec6)

    if not comp_ids:
        issues.append("第 4 節未偵測到任何穩定元件代號（Component ID，如 `A1`）。")
    if not matrix_ids:
        issues.append("第 6 節未偵測到互動反應矩陣元件代號。")
    if comp_ids and matrix_ids:
        missing_in_matrix = [c for c in comp_ids if c not in matrix_ids]
        extra_in_matrix = [c for c in matrix_ids if c not in comp_ids]
        if missing_in_matrix:
            issues.append(f"以下元件在第 4 節有定義，但漏列於第 6 節互動矩陣：{', '.join(missing_in_matrix)}")
        if extra_in_matrix:
            issues.append(f"以下元件出現於第 6 節互動矩陣，但未在第 4 節定義：{', '.join(extra_in_matrix)}")

    if sec6 and not re.search(r"(?:Filter|Highlight|Unchanged|重算|標亮|不動)", sec6, re.IGNORECASE):
        issues.append("第 6 節互動反應矩陣缺少明確行為標籤（Filter / Highlight / Unchanged 或 重算 / 標亮 / 不動）。")

    sec3 = _extract_md_section(text, 3)
    for line in sec3.splitlines():
        if re.search(r"(?:禁|不可|嚴禁|避免|不得)", line):
            continue
        if re.search(r"(?:sum\s*\(\s*totalUsers\s*\)|Σ\s*使用者總數)", line, re.IGNORECASE):
            issues.append(f"第 3 節疑似將不可加總之去重人數直接相加：{line.strip()[:80]}")

    passed = len(issues) == 0
    stats_line = (
        f"📋 Format E 規格書檢查（{p.name}｜元件 {len(comp_ids)} 個）："
        + ("全部通過！" if passed else f"發現 {len(issues)} 項問題。")
    )
    return {
        "passed": passed,
        "spec_path": str(p),
        "component_ids": comp_ids,
        "matrix_ids": matrix_ids,
        "issues": issues,
        "warnings": warnings,
        "stats_line": stats_line,
    }


def verify_dashboard_bundle(
    dashboard_dir: str,
    spec_md_path: str | None = None,
    data_mode: str = "auto",
) -> dict:
    """
    Verify a Format E zero-backend interactive web dashboard directory:
    1. Required files exist: `index.html`, `css/style.css`, `js/gephi_palette.js`, `js/dashboard.js`,
       `.nojekyll`, `.gitignore`, `README.md`.
    2. `.gitignore` includes ignore rules for `.netlify/` and `.wrangler/` CLI state directories.
    3. `index.html` does NOT load `cdn.tailwindcss.com` and uses strict `./` relative local paths.
    4. Data mode honesty check (`auto` | `google_sheets_live` | `offline_bundled`):
       - `google_sheets_live`: requires `js/config.js` with `SHEET_CSV_URLS`, FORBIDS stale local
         `data/*_data.js|json` fallback files, and requires an honest error panel (`role="alert"` / `connection-error`).
       - `offline_bundled`: requires BOTH `data/*_data.js` and `data/*_data.json`, and checks synthetic
         demo watermark disclosure when `is_synthetic_demo: true`.
    5. `css/style.css` includes `:root`, `tabular-nums`, and zero-alpha badge backgrounds.
    6. Optional `spec_md_path` closure: every Component ID exists as `data-component-id="<ID>"` in `index.html`.
    7. Audits `test-desktop.json` / `test-mobile.json` when present (overflow, text/marker overlaps, clipping).
    8. No nested `.git` directory remains inside `dashboard_dir`.
    """
    import json as _json
    import re

    d = Path(dashboard_dir).resolve()
    if not d.exists() or not d.is_dir():
        raise FileNotFoundError(f"Dashboard directory not found: {d}")

    issues: list[str] = []
    warnings: list[str] = []
    required_files = [
        "index.html",
        "css/style.css",
        "js/gephi_palette.js",
        "js/dashboard.js",
        ".nojekyll",
        ".gitignore",
        "README.md",
    ]
    missing = [rel for rel in required_files if not (d / rel).is_file()]
    if missing:
        issues.append(f"缺少必要網站專案檔案：{', '.join(missing)}")

    gitignore_path = d / ".gitignore"
    if gitignore_path.is_file():
        gi_lines = {
            line.strip().rstrip("/")
            for line in gitignore_path.read_text(encoding="utf-8", errors="replace").splitlines()
            if line.strip() and not line.strip().startswith("#")
        }
        if ".netlify" not in gi_lines or ".wrangler" not in gi_lines:
            issues.append("`.gitignore` 缺少 `.netlify/` 或 `.wrangler/`（部署 CLI 狀態資料夾）忽略規則。")

    index_path = d / "index.html"
    html_text = index_path.read_text(encoding="utf-8", errors="replace") if index_path.is_file() else ""
    if index_path.is_file():
        if "cdn.tailwindcss.com" in html_text:
            issues.append("偵測到禁用之執行期 `cdn.tailwindcss.com`（須將樣式完整寫入 `./css/style.css`）。")
        abs_paths = re.findall(r"""(?:src|href)\s*=\s*["'](/(?!/)[^"']*)["']""", html_text, re.IGNORECASE)
        if abs_paths:
            issues.append(f"index.html 偵測到以 `/` 開頭的根目錄絕對路徑（必須改用 `./` 相對路徑）：{', '.join(abs_paths[:5])}")

    config_path = d / "js/config.js"
    config_text = config_path.read_text(encoding="utf-8", errors="replace") if config_path.is_file() else ""
    dash_js_path = d / "js/dashboard.js"
    dash_js_text = dash_js_path.read_text(encoding="utf-8", errors="replace") if dash_js_path.is_file() else ""

    resolved_mode = data_mode
    if resolved_mode == "auto":
        if config_text and ("SHEET_CSV_URLS" in config_text or "gviz/tq?tqx=out:csv" in config_text):
            resolved_mode = "google_sheets_live"
        else:
            resolved_mode = "offline_bundled"

    data_dir = d / "data"
    if resolved_mode == "google_sheets_live":
        if not config_path.is_file() or "SHEET_CSV_URLS" not in config_text:
            issues.append("活連 Google Sheets 模式缺少 `js/config.js` 或 `SHEET_CSV_URLS` 設定。")
        if data_dir.is_dir():
            stale_files = list(data_dir.glob("*_data.js")) + list(data_dir.glob("*_data.json"))
            if stale_files:
                issues.append(
                    f"活連 Google Sheets 模式嚴禁同時打包本機舊資料備胎：{', '.join(f.name for f in stale_files[:4])}"
                )
        if html_text and not (re.search(r'role\s*=\s*["\']alert["\']', html_text) or "connection-error" in html_text):
            issues.append("活連 Google Sheets 模式缺少斷線誠實提示區塊（`role=\"alert\"` 或 `connection-error`）。")
        if dash_js_text and "no-store" not in dash_js_text:
            warnings.append("建議於 `js/dashboard.js` 的 `fetch()` 加入 `cache: \"no-store\"` 以確保取得最新試算表資料。")
    else:
        if not data_dir.is_dir():
            issues.append("缺少 `data/` 目錄。")
        else:
            js_files = list(data_dir.glob("*_data.js"))
            json_files = list(data_dir.glob("*_data.json"))
            if not js_files:
                issues.append("`data/` 缺少離線防 CORS 用 `*_data.js` 檔（須與 `.json` 雙檔並存）。")
            if not json_files:
                issues.append("`data/` 缺少標準 `*_data.json` 檔。")
            for jf in json_files:
                try:
                    jdata = _json.loads(jf.read_text(encoding="utf-8", errors="replace"))
                    if isinstance(jdata, dict) and jdata.get("is_synthetic_demo") is True:
                        combined = html_text + "\n" + dash_js_text
                        if not re.search(r"(?:示範|模擬|synthetic)", combined, re.IGNORECASE):
                            issues.append(f"`{jf.name}` 標註為示範模擬資料，但頁面未揭露「示範／模擬」浮水印提示。")
                except Exception:
                    warnings.append(f"無法解析 `{jf.name}` JSON 以檢查示範資料標記。")

    css_path = d / "css/style.css"
    if css_path.is_file():
        css_text = css_path.read_text(encoding="utf-8", errors="replace")
        if ":root" not in css_text:
            issues.append("`css/style.css` 缺少 `:root` 色彩變數定義區塊。")
        if "tabular-nums" not in css_text:
            issues.append("`css/style.css` 缺少 `font-variant-numeric: tabular-nums` 等寬數字對齊設定。")
        for blk in re.finditer(r"(\.(?:delta-pill|badge|tag)[^{]*)\{([^}]*)\}", css_text):
            if re.search(r"background(?:-color)?\s*:[^;]*rgba\s*\(", blk.group(2), re.IGNORECASE):
                issues.append(f"`css/style.css` 偵測到禁用之 Alpha 假底色（`{blk.group(1).strip()}` 不可使用 `rgba(...)` 作為徽章背景）。")

    if spec_md_path:
        spec_report = verify_dashboard_spec(spec_md_path)
        if not spec_report["passed"]:
            issues.extend(f"[Spec] {m}" for m in spec_report["issues"])
        if html_text and spec_report["component_ids"]:
            dom_ids = set(re.findall(r'data-component-id\s*=\s*["\']([^"\']+)["\']', html_text))
            missing_dom = [cid for cid in spec_report["component_ids"] if cid not in dom_ids]
            if missing_dom:
                issues.append(f"`index.html` 缺少以下規格書定義之 `data-component-id`：{', '.join(missing_dom)}")

    qa_reports = [d / "test-desktop.json", d / "test-mobile.json"]
    found_qa = False
    for qp in qa_reports:
        if not qp.is_file():
            continue
        found_qa = True
        try:
            qdata = _json.loads(qp.read_text(encoding="utf-8", errors="replace"))
            if qdata.get("status") != "PASS":
                issues.append(f"`{qp.name}` 狀態非 PASS（實際：{qdata.get('status')}）。")
            checks = qdata.get("checks") or {}
            if checks.get("horizontal_overflow") is True:
                issues.append(f"`{qp.name}` 偵測到水平破版捲軸（horizontal_overflow=true）。")
            for k, v in checks.items():
                if ("overlap" in k.lower() or "clipped" in k.lower()) and isinstance(v, (int, float)) and v > 0:
                    issues.append(f"`{qp.name}` 偵測到視覺碰撞或切字：`{k} = {v}`。")
        except Exception as exc:
            issues.append(f"`{qp.name}` JSON 解析失敗：{exc}")
    if not found_qa:
        warnings.append("尚未找到 `test-desktop.json` / `test-mobile.json` 雙視口 QA 測試紀錄。")

    if (d / ".git").exists():
        issues.append("偵測到儀表板目錄內有 `.git`！Format E 嚴禁在儀表板目錄 git init；公開部署請透過暫存區或 `git subtree split`。")

    stats_line = (
        f"🌐 Format E 網站結構檢查（{d.name}｜模式：{resolved_mode}）："
        + ("全部規範通過！" if not issues else f"發現 {len(issues)} 項待修問題。")
        + (f"（另有 {len(warnings)} 項警示）" if warnings else "")
    )
    return {
        "passed": len(issues) == 0,
        "dashboard_dir": str(d),
        "data_mode": resolved_mode,
        "issues": issues,
        "warnings": warnings,
        "stats_line": stats_line,
    }


def check_matplotlib_text_collisions(
    fig,
    shrink_pt: float = 1.5,
    print_report: bool = True,
) -> dict:
    """
    Zero-visual-token pre-check for Matplotlib figures (Format A / D / E static PNGs) before `view_file`:
    - Checks ONLY visible text-on-text collisions (each text bbox shrunk by `shrink_pt` pt on all 4 sides)
      and text-vs-canvas out-of-bounds.
    - Ignores gridlines/patches, hidden axes (`ax.axis("off")`), and `Annotation` arrow tips
      by querying `Text.get_window_extent()` directly.
    Returns dict with `passed`, `text_count`, `overlaps`, `out_of_bounds`, `issues`, `stats_line`.
    """
    from matplotlib.text import Text  # type: ignore

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fig_w, fig_h = fig.canvas.get_width_height()
    shrink_px = float(shrink_pt) * (float(fig.dpi) / 72.0)

    seen: set[int] = set()
    artists: list[tuple[str, Text]] = []

    def _add(t) -> None:
        if t is None or id(t) in seen:
            return
        seen.add(id(t))
        txt = (t.get_text() or "").strip()
        if not txt or not t.get_visible() or t.get_alpha() == 0:
            return
        artists.append((txt.replace("\n", " ")[:24], t))

    for t in fig.texts:
        _add(t)
    for ax in fig.axes:
        if not ax.get_visible():
            continue
        for t in ax.texts:
            _add(t)
        for t in (ax.title, getattr(ax, "_left_title", None), getattr(ax, "_right_title", None)):
            _add(t)
        leg = ax.get_legend()
        if leg is not None and leg.get_visible():
            for t in leg.get_texts():
                _add(t)
            _add(leg.get_title())
        if ax.axison:
            if ax.xaxis.get_visible():
                _add(ax.xaxis.label)
                for t in ax.get_xticklabels():
                    _add(t)
            if ax.yaxis.get_visible():
                _add(ax.yaxis.label)
                for t in ax.get_yticklabels():
                    _add(t)

    boxes = []
    for label, t in artists:
        bb = Text.get_window_extent(t, renderer=renderer)
        if bb.width <= 0 or bb.height <= 0:
            continue
        boxes.append((label, bb))

    overlaps: list[dict] = []
    out_of_bounds: list[dict] = []
    for i, (label, bb) in enumerate(boxes):
        if bb.x0 < -shrink_px or bb.y0 < -shrink_px or bb.x1 > fig_w + shrink_px or bb.y1 > fig_h + shrink_px:
            out_of_bounds.append(
                {
                    "text": label,
                    "bbox_px": (round(float(bb.x0)), round(float(bb.y0)), round(float(bb.x1)), round(float(bb.y1))),
                    "canvas_px": (int(fig_w), int(fig_h)),
                }
            )
        sx0, sy0, sx1, sy1 = bb.x0 + shrink_px, bb.y0 + shrink_px, bb.x1 - shrink_px, bb.y1 - shrink_px
        if sx0 >= sx1 or sy0 >= sy1:
            continue
        for j in range(i + 1, len(boxes)):
            label2, bb2 = boxes[j]
            tx0, ty0, tx1, ty1 = bb2.x0 + shrink_px, bb2.y0 + shrink_px, bb2.x1 - shrink_px, bb2.y1 - shrink_px
            if tx0 >= tx1 or ty0 >= ty1:
                continue
            ix = min(sx1, tx1) - max(sx0, tx0)
            iy = min(sy1, ty1) - max(sy0, ty0)
            if ix > 0 and iy > 0:
                overlaps.append(
                    {
                        "text_a": label,
                        "text_b": label2,
                        "overlap_px": (round(float(ix), 1), round(float(iy), 1)),
                    }
                )

    issues: list[str] = []
    if overlaps:
        detail = "; ".join(f"「{o['text_a']}」×「{o['text_b']}」({o['overlap_px'][0]}×{o['overlap_px'][1]}px)" for o in overlaps)
        issues.append(f"偵測到文字重疊：{detail}")
    if out_of_bounds:
        detail = ", ".join(f"「{o['text']}」" for o in out_of_bounds)
        issues.append(f"偵測到文字超出畫布邊界：{detail}")

    stats_line = (
        f"🔍 Matplotlib 文字快篩：檢查 {len(boxes)} 個文字元件，"
        f"重疊 {len(overlaps)} 處，出界 {len(out_of_bounds)} 處。"
    )
    if print_report and issues:
        print(stats_line)
        for iss in issues:
            print(f"[TEXT_WARN] {iss}")

    return {
        "passed": len(issues) == 0,
        "text_count": len(boxes),
        "overlaps": overlaps,
        "out_of_bounds": out_of_bounds,
        "issues": issues,
        "stats_line": stats_line,
    }


def check_diverging_bar_balance(
    fig,
    ax=None,
    center: float = 0.0,
    max_left_margin: float = 0.38,
    max_center_offset: float = 0.16,
    print_report: bool = True,
) -> dict:
    """
    Zero-visual-token QA check for diverging bar charts (`plot_diverging_bar`):
    - Measures `left_margin = ax.get_position().x0` (detecting excessive left whitespace).
    - Measures `center_fig_x` (where `x = center` lands across the figure width) and flags
      noticeable rightward drift (`abs(center_fig_x - 0.50) > max_center_offset`).
    """
    target_ax = ax
    if target_ax is None:
        for cand in fig.axes:
            if cand.get_visible() and cand.axison:
                target_ax = cand
                break
        if target_ax is None and fig.axes:
            target_ax = fig.axes[0]

    if target_ax is None:
        return {
            "passed": True,
            "left_margin": None,
            "center_fig_x": None,
            "center_offset": None,
            "issues": [],
            "stats_line": "⚖️ 發散長條圖置中檢核：畫布無可量測座標軸。",
        }

    fig.canvas.draw()
    pos = target_ax.get_position()
    left_margin = float(pos.x0)
    x_lo, x_hi = target_ax.get_xlim()
    center_frac = (float(center) - float(x_lo)) / max(1e-9, float(x_hi) - float(x_lo))
    center_fig_x = left_margin + float(pos.width) * center_frac
    center_offset = abs(center_fig_x - 0.50)

    issues: list[str] = []
    if left_margin > float(max_left_margin):
        issues.append(
            f"左側 Y 軸邊距過寬（left={left_margin:.2f} > {float(max_left_margin):.2f}），"
            "容易造成過寬左白邊並擠壓長條區，建議精簡標籤或斷為兩行。"
        )
    if center_offset > float(max_center_offset):
        issues.append(
            f"發散基準線 x={center} 水平偏移畫布中心（center_fig_x={center_fig_x:.2f}，"
            f"偏離 0.50 達 {center_offset:.2f} > {float(max_center_offset):.2f}），"
            "建議改用 `plot_diverging_bar(..., auto_adjust_left=True, symmetric_xlim=True)`。"
        )

    passed = len(issues) == 0
    stats_line = (
        f"⚖️ 發散長條圖平衡檢核：left={left_margin:.3f}, center_fig_x={center_fig_x:.3f} "
        f"（{'通過' if passed else '警示'}）。"
    )
    if print_report and issues:
        print(stats_line)
        for iss in issues:
            print(f"[DIVERGING_WARN] {iss}")

    return {
        "passed": passed,
        "left_margin": round(left_margin, 4),
        "center_fig_x": round(center_fig_x, 4),
        "center_offset": round(center_offset, 4),
        "issues": issues,
        "stats_line": stats_line,
    }


def verify_source_citations(md_path_or_text: str, sources_ledger_path: str) -> dict:
    """
    Optional citation integrity check (used only when strict citation ledger `[S#]`
    output is explicitly requested by the user or target format):
    - Parses all defined `[S#]` entries from `00_sources_and_citations.md`.
    - Scans `md_path_or_text` (excluding fenced/inline code) for `[S#]` references
      and flags any orphan `[S#]` IDs missing from the ledger.
    """
    ledger_p = Path(sources_ledger_path).resolve()
    if not ledger_p.is_file():
        raise FileNotFoundError(f"Citation ledger file not found: {ledger_p}")
    ledger_text = ledger_p.read_text(encoding="utf-8")

    defined_raw = {f"S{m}" for m in re.findall(r"\[S(\d+)\]", ledger_text)}
    defined_ids = sorted(defined_raw, key=lambda x: int(x[1:]))

    doc_p = Path(md_path_or_text)
    doc_text = doc_p.read_text(encoding="utf-8") if (doc_p.exists() and doc_p.is_file()) else str(md_path_or_text)
    prose = re.sub(r"```.*?```", "", doc_text, flags=re.DOTALL)
    prose = re.sub(r"`[^`\n]+`", "", prose)

    used_raw = {f"S{m}" for m in re.findall(r"\[S(\d+)\]", prose)}
    used_ids = sorted(used_raw, key=lambda x: int(x[1:]))

    orphan_ids = [cid for cid in used_ids if cid not in defined_raw]
    unused_ids = [cid for cid in defined_ids if cid not in used_raw]
    issues: list[str] = []
    if orphan_ids:
        issues.append(
            f"偵測到未定義於來源帳本 ({ledger_p.name}) 之孤兒引用編號：{', '.join(f'[{c}]' for c in orphan_ids)}"
        )

    passed = len(issues) == 0
    stats_line = (
        f"📚 引用帳本檢核（{ledger_p.name}）：帳本共 {len(defined_ids)} 筆，正文引用 {len(used_ids)} 筆，"
        f"孤兒編號 {len(orphan_ids)} 筆（{'通過' if passed else '失敗'}）。"
    )
    return {
        "passed": passed,
        "defined_ids": defined_ids,
        "used_ids": used_ids,
        "orphan_ids": orphan_ids,
        "unused_ids": unused_ids,
        "issues": issues,
        "stats_line": stats_line,
    }


def verify_color_registry(session_dir: str) -> dict:
    """
    Verify session-level category color consistency across `<session_dir>/02_color_registry.json`
    and any embedded Format E `js/gephi_palette.js` files under `session_dir`.
    Returns dict with `passed`, `session_dir`, `issues`, `warnings`, `stats_line`.
    """
    import json
    import re
    from color_registry import REGISTRY_FILENAME, CategoryColorRegistry

    s_dir = Path(session_dir).resolve()
    issues: list[str] = []
    warnings: list[str] = []

    if not s_dir.is_dir():
        issues.append(f"Session directory does not exist: {s_dir}")
        return {
            "passed": False,
            "session_dir": str(s_dir),
            "issues": issues,
            "warnings": warnings,
            "stats_line": f"🎨 色彩登記表檢查（{s_dir.name}）：工作階段目錄不存在。",
        }

    reg_path = s_dir / REGISTRY_FILENAME
    if not reg_path.is_file():
        issues.append(f"缺少工作階段色彩登記表：{reg_path}")
        return {
            "passed": False,
            "session_dir": str(s_dir),
            "issues": issues,
            "warnings": warnings,
            "stats_line": f"🎨 色彩登記表檢查（{s_dir.name}）：缺少 {REGISTRY_FILENAME}。",
        }

    try:
        reg = CategoryColorRegistry(reg_path)
    except Exception as exc:
        issues.append(f"無法載入 {REGISTRY_FILENAME}：{exc}")
        return {
            "passed": False,
            "session_dir": str(s_dir),
            "issues": issues,
            "warnings": warnings,
            "stats_line": f"🎨 色彩登記表檢查（{s_dir.name}）：登記表格式錯誤。",
        }

    for msg in reg.audit():
        if msg.startswith("WARN:"):
            warnings.append(msg)
        else:
            issues.append(msg)

    expected_js_colors = {k: str(v).upper() for k, v in reg.to_js_entity_colors().items()}
    js_files = sorted(p for p in s_dir.rglob("gephi_palette.js") if p.parent.name == "js")
    for js_path in js_files:
        text = js_path.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"entityColors\s*:\s*(\{.*?\})", text, re.DOTALL)
        if not match:
            issues.append(f"{js_path.relative_to(s_dir)} 缺少 `entityColors` 區塊。")
            continue
        try:
            parsed = json.loads(match.group(1))
        except Exception as exc:
            issues.append(f"{js_path.relative_to(s_dir)} 的 `entityColors` JSON 解析失敗：{exc}")
            continue
        actual_js_colors = {str(k): str(v).upper() for k, v in parsed.items()}
        if actual_js_colors != expected_js_colors:
            issues.append(
                f"{js_path.relative_to(s_dir)} 的 `entityColors` ({actual_js_colors}) "
                f"與登記表 ({expected_js_colors}) 不一致。"
            )

    passed = len(issues) == 0
    stats_line = (
        f"🎨 色彩登記表檢查（{s_dir.name}）："
        + ("全部一致通過！" if passed else f"發現 {len(issues)} 項不一致。")
        + (f"（另有 {len(warnings)} 項警示）" if warnings else "")
    )
    return {
        "passed": passed,
        "session_dir": str(s_dir),
        "issues": issues,
        "warnings": warnings,
        "stats_line": stats_line,
    }


if __name__ == "__main__":
    with suppress(AttributeError, OSError, ValueError):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Render PDF/PPTX to temporary PNG previews, build Option C QA grids, verify outputs, and clean up `02_outputs/`.")
    parser.add_argument("target", nargs="?", default=None, help="Optional positional path to .pdf/.pptx/.md file or directory to clean up.")
    parser.add_argument("--input", "-i", type=str, default=None, help="Path to .pdf or .pptx file to render into preview PNGs.")
    parser.add_argument("--slides", type=str, default=None, help="Optional comma-separated 1-based slide indices for partial PPTX re-render (e.g., 1,4).")
    parser.add_argument("--qa-grids", action="store_true", help="When rendering a .pptx, also build 4x4 contact sheet and 1920x1080 HD 2x2 QA grids.")
    parser.add_argument("--verify-medium", "-m", type=str, default=None, help="Path to 02_medium_article.md to verify separated word count and Medium syntax.")
    parser.add_argument("--min-words", type=int, default=None, help="Optional user-specified minimum body word count floor for Medium verification.")
    parser.add_argument("--max-words", type=int, default=None, help="Optional user-specified maximum body word count ceiling for Medium verification.")
    parser.add_argument("--require-footer", action="store_true", help="Fail Medium verification if trailing `---` endnote/source section is missing.")
    parser.add_argument("--exact-numbers", action="store_true", help="Disable Medium prose rounding/approximation warnings when user selected exact numbers mode.")
    parser.add_argument("--verify-citations", type=str, default=None, help="Optional path to generated .md file to verify `[S#]` citation IDs against `--sources-ledger`.")
    parser.add_argument("--sources-ledger", type=str, default=None, help="Path to `00_sources_and_citations.md` used with `--verify-citations`.")
    parser.add_argument("--verify-pptx", "-p", type=str, default=None, help="Path to .pptx file to verify two-track physical/typography/collision/fidelity rules & Speaker Notes.")
    parser.add_argument("--pptx-profile", type=str, default="reading", choices=["reading", "live"], help="PPTX verification profile (default: reading >=12.0pt; live >=16.0pt).")
    parser.add_argument("--min-font-pt", type=float, default=None, help="Optional override for minimum content font size floor in pt.")
    parser.add_argument("--spec-lock", type=str, default=None, help="Optional path to 02c_slide_spec_lock.json for copy/numeric fidelity & family checks.")
    parser.add_argument("--verify-dashboard", "-d", type=str, default=None, help="Path to Format E dashboard directory to verify bundle hygiene.")
    parser.add_argument("--verify-dashboard-spec", type=str, default=None, help="Path to Format E 10-section 02e_dashboard_spec.md to verify completeness & ID closure.")
    parser.add_argument("--spec-md", type=str, default=None, help="Optional path to 02e_dashboard_spec.md for DOM data-component-id closure check.")
    parser.add_argument("--data-mode", type=str, default="auto", choices=["auto", "google_sheets_live", "offline_bundled"], help="Data honesty mode for --verify-dashboard.")
    parser.add_argument("--verify-colors", type=str, default=None, help="Path to session directory to verify 02_color_registry.json and JS entityColors consistency.")
    parser.add_argument("--out-dir", "-o", type=str, default=None, help="Output directory for preview PNGs and QA grids.")
    parser.add_argument("--dpi", type=int, default=180, help="DPI for PDF rasterization (default: 180).")
    parser.add_argument("--cleanup", "-c", nargs="?", const="__USE_TARGET__", default=None, help="Clean up temporary preview & QA grid artifacts in target directory.")
    args = parser.parse_args()

    input_file = args.input
    cleanup_dir = None

    if args.verify_medium:
        report = verify_medium_article_words(
            args.verify_medium,
            min_body_words=args.min_words,
            max_body_words=args.max_words,
            require_hr_footer=args.require_footer,
            exact_numbers=args.exact_numbers,
        )
        print(report["stats_line"])
        for w_msg in report.get("warnings", []):
            print(f"[WARN] {w_msg}")
        if not report["passed"]:
            for iss in report["issues"]:
                print(f"[ISSUE] {iss}")
            sys.exit(1)
        sys.exit(0)

    if args.verify_citations:
        if not args.sources_ledger:
            print("[ISSUE] --verify-citations requires --sources-ledger <00_sources_and_citations.md>")
            sys.exit(1)
        report = verify_source_citations(args.verify_citations, args.sources_ledger)
        print(report["stats_line"])
        if not report["passed"]:
            for iss in report["issues"]:
                print(f"[ISSUE] {iss}")
            sys.exit(1)
        sys.exit(0)

    if args.verify_pptx:
        report = verify_pptx_structure(
            args.verify_pptx,
            min_font_pt=args.min_font_pt,
            profile=args.pptx_profile,
            spec_lock_path=args.spec_lock,
        )
        print(report["stats_line"])
        if report.get("high_risk_slides"):
            print(f"[HIGH_RISK] Slides {report['high_risk_slides']}")
        for w_msg in report.get("warnings", []):
            print(f"[WARN] {w_msg}")
        if not report["passed"]:
            for iss in report["issues"]:
                print(f"[ISSUE] {iss}")
            sys.exit(1)
        sys.exit(0)

    if args.verify_dashboard_spec:
        report = verify_dashboard_spec(args.verify_dashboard_spec)
        print(report["stats_line"])
        for w_msg in report.get("warnings", []):
            print(f"[WARN] {w_msg}")
        if not report["passed"]:
            for iss in report["issues"]:
                print(f"[ISSUE] {iss}")
            sys.exit(1)
        sys.exit(0)

    if args.verify_dashboard:
        report = verify_dashboard_bundle(
            args.verify_dashboard,
            spec_md_path=args.spec_md,
            data_mode=args.data_mode,
        )
        print(report["stats_line"])
        for w_msg in report.get("warnings", []):
            print(f"[WARN] {w_msg}")
        if not report["passed"]:
            for iss in report["issues"]:
                print(f"[ISSUE] {iss}")
            sys.exit(1)
        sys.exit(0)

    if args.verify_colors:
        import json as _json

        report = verify_color_registry(args.verify_colors)
        print(_json.dumps(report, ensure_ascii=False, indent=2))
        if not report["passed"]:
            sys.exit(1)
        sys.exit(0)

    if args.cleanup is not None:
        cleanup_dir = args.target if args.cleanup == "__USE_TARGET__" else args.cleanup
        if not cleanup_dir:
            cleanup_dir = "."
    elif args.target:
        t_path = Path(args.target).resolve()
        if t_path.is_dir():
            cleanup_dir = str(t_path)
        elif t_path.suffix.lower() == ".md":
            report = verify_medium_article_words(
                str(t_path),
                min_body_words=args.min_words,
                max_body_words=args.max_words,
                require_hr_footer=args.require_footer,
                exact_numbers=args.exact_numbers,
            )
            print(report["stats_line"])
            for w_msg in report.get("warnings", []):
                print(f"[WARN] {w_msg}")
            if not report["passed"]:
                for iss in report["issues"]:
                    print(f"[ISSUE] {iss}")
                sys.exit(1)
        else:
            input_file = str(t_path)

    if input_file:
        in_path = Path(input_file).resolve()
        ext = in_path.suffix.lower()
        parsed_slides = (
            [int(tok.strip()) for tok in args.slides.split(",") if tok.strip()]
            if args.slides
            else None
        )
        if ext == ".pdf":
            files = render_pdf_to_pngs(str(in_path), out_dir=args.out_dir, dpi=args.dpi, page_indices=parsed_slides)
        elif ext in (".pptx", ".ppt"):
            files = render_pptx_to_pngs(str(in_path), out_dir=args.out_dir, slide_indices=parsed_slides)
            if args.qa_grids and files:
                out_root = Path(args.out_dir).resolve() if args.out_dir else in_path.parent
                cs_path = build_pptx_contact_sheet(files, str(out_root / f"{QA_CONTACT_PREFIX}{in_path.stem}.png"))
                print(f"[CONTACT] {cs_path}")
                grid_paths = build_pptx_qa_grids(files, str(out_root), prefix=in_path.stem)
                for gp in grid_paths:
                    print(f"[QA_GRID] {gp}")
        else:
            raise ValueError(f"Unsupported file extension '{ext}'. Expected .pdf or .pptx.")
        for f in files:
            print(f"[PREVIEW] {f}")

    if cleanup_dir:
        deleted = cleanup_preview_artifacts(cleanup_dir)
        print(f"[CLEANUP] Removed {len(deleted)} temporary artifact(s) from {cleanup_dir}")
