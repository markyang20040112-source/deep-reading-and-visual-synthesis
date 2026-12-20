"""
Safety-net test suite for the tree-structured Markdown architecture of
`deep-reading-and-visual-synthesis`.

Verifies:
1. Structural completeness of `shared/` and all 5 `formats/format_*` branches,
   and complete removal of obsolete `phase2_output/`.
2. Zero broken relative Markdown links across all active skill `.md` files and
   root `README.md`.
3. Zero stale references to removed `phase2_output/` / `layer2_advisor_` /
   `layer3_advisor_` / legacy spec filenames in active docs.
4. Strict UTF-8 byte-size redlines for trunk files (`SKILL.md`, `shared/router.md`,
   `shared/blueprint_template.md`, `shared/style_and_color_core.md`).
5. Core architectural invariants (trunk+branch blueprint, hybrid overrides,
   Subagent isolation + sequential fallback, self-sufficient diagram boundaries).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

TESTS_DIR = Path(__file__).resolve().parent
SKILL_ROOT = TESTS_DIR.parent
REPO_ROOT = SKILL_ROOT.parents[2]
ROOT_README = REPO_ROOT / "README.md"
ROOT_README_EN = REPO_ROOT / "README.en.md"
ARCH_GUIDE = REPO_ROOT / "技能說明與架構圖" / "技能介紹與架構指南.md"

MD_TOKEN_RE = re.compile(
    r"```.*?```"                                                # fenced code block (ignore)
    r"|`[^`\n]+`"                                               # inline literal code span (ignore)
    r"|!?\[(?:`[^`\n]+`|[^\]])*\]\(((?:[^()\s]|(?:\([^()\s]*\)))+(?:\s+\"[^\"]*\")?)\)",  # real markdown link/image (supports balanced parens in URL)
    re.DOTALL,
)

BACKTICK_SKILL_PATH_RE = re.compile(
    r"`((?:\.\./)?(?:formats/|format_[a-e]_|shared/|phase1_reading/|setup/|scripts/)[A-Za-z0-9_./-]+\.(?:md|py|js|json))`"
)

STALE_TOKENS = [
    "phase2_output/",
    "phase2_output_router.md",
    "layer2_advisor_",
    "layer3_advisor_",
    "visual_cognition_principles.md",
    "visual_diagram_matplotlib_spec.md",
    "document_report_spec.md",
    "medium_column_spec.md",
    "presentation_slide_spec.md",
    "quantitative_chart_spec.md",
    "data_dashboard_spec.md",
    "chart_family1_ranking_and_deviation.md",
    "chart_family2_trend_and_comparison.md",
    "chart_family3_composition_and_flow.md",
    "distribution_and_density_chart_spec.md",
    "chart_family5_multivariate_and_spatial.md",
    "Phase 2 三層決策",
    "Phase 2 三層生成藍圖",
    "Layer 3 Armory",
    "render_html_svg_to_png",
]

SIZE_SOFT_LIMITS = {
    "SKILL.md": 8 * 1024,
    "phase1_reading/phase1_socratic_reading_guide.md": 8 * 1024,
    "shared/router.md": 8 * 1024,
    "shared/blueprint_template.md": 6 * 1024,
    "shared/style_and_color_core.md": 8 * 1024,
}
SIZE_HARD_LIMITS = {
    "SKILL.md": 10 * 1024,
    "phase1_reading/phase1_socratic_reading_guide.md": 10 * 1024,
    "shared/router.md": 10 * 1024,
    "shared/blueprint_template.md": 8 * 1024,
    "shared/style_and_color_core.md": 10 * 1024,
}


def _collect_active_md_files() -> list[Path]:
    md_files: list[Path] = []
    for p in sorted(SKILL_ROOT.rglob("*.md")):
        rel_parts = p.relative_to(SKILL_ROOT).parts
        # Exclude gitignored / user-local private style profiles
        if len(rel_parts) >= 2 and rel_parts[0] == "config" and rel_parts[1] in ("owner_styles", "user_styles"):
            continue
        md_files.append(p)
    for extra_doc in (ROOT_README, ROOT_README_EN, ARCH_GUIDE):
        if extra_doc.exists():
            md_files.append(extra_doc)
    return md_files


def _extract_markdown_link_targets(text: str) -> list[str]:
    targets: list[str] = []
    for match in MD_TOKEN_RE.finditer(text):
        raw = match.group(1)
        if raw is not None:
            targets.append(raw.strip())
    return targets


def test_1_structural_completeness() -> None:
    obsolete = SKILL_ROOT / "phase2_output"
    assert not obsolete.exists(), f"Obsolete directory still exists: {obsolete}"
    obsolete_build = SKILL_ROOT / "formats/format_e_dashboard/02_build.md"
    assert not obsolete_build.exists(), f"Obsolete Format E monolith still exists: {obsolete_build}"

    required_paths = [
        "SKILL.md",
        "THEORY_ARCHIVE.md",
        # Phase 1 + optional 0-read modules
        "phase1_reading/phase1_socratic_reading_guide.md",
        "phase1_reading/mode1_article_socratic_protocol.md",
        "phase1_reading/mode2_dataset_codebook_protocol.md",
        "phase1_reading/modules/citation_vault_protocol.md",
        "phase1_reading/modules/auto_research_protocol.md",
        "phase1_reading/modules/codebook_prep_protocol.md",
        "phase1_reading/modules/corpus_graph_protocol.md",
        "phase1_reading/modules/doc_only_and_tracking_protocol.md",
        "scripts/corpus_graph_bridge.py",
        "scripts/dashboard_engine.py",
        # Thin trunk shared/
        "shared/router.md",
        "shared/blueprint_template.md",
        "shared/style_and_color_core.md",
        "shared/visual_cognition_core.md",
        "shared/editorial_narrative_spec.md",
        "shared/creative_armory/INDEX.md",
        "shared/creative_armory/cases/01_texture_and_container/glass_liquid_bars.md",
        "shared/creative_armory/cases/01_texture_and_container/masked_texture_wedges.md",
        "shared/creative_armory/cases/01_texture_and_container/sprite_coord_scatter.md",
        "shared/creative_armory/cases/02_structural_geometry/.gitkeep",
        "shared/creative_armory/cases/03_spatial_and_thematic/diagram_spatial_metaphors.md",
        "shared/creative_armory/cases/03_spatial_and_thematic/thematic_palette_frame.md",
        # Format A
        "formats/format_a_diagram/01_plan.md",
        "formats/format_a_diagram/02_build.md",
        "formats/format_a_diagram/03_qa.md",
        # Format B
        "formats/format_b_document/01_plan.md",
        "formats/format_b_document/genres/empirical_data.md",
        "formats/format_b_document/genres/analytical_argument.md",
        "formats/format_b_document/genres/narrative_reflection.md",
        "formats/format_b_document/genres/structured_blueprint.md",
        "formats/format_b_document/02_build_pdf.md",
        "formats/format_b_document/02_build_medium.md",
        "formats/format_b_document/03_qa.md",
        # Format C
        "formats/format_c_slides/01_plan.md",
        "formats/format_c_slides/02_build.md",
        "formats/format_c_slides/03_qa.md",
        # Format D + 5 families
        "formats/format_d_charts/01_plan.md",
        "formats/format_d_charts/02_build_core.md",
        "formats/format_d_charts/03_qa.md",
        "formats/format_d_charts/families/family1_ranking_and_deviation.md",
        "formats/format_d_charts/families/family2_trend_and_comparison.md",
        "formats/format_d_charts/families/family3_composition_and_flow.md",
        "formats/format_d_charts/families/family4_distribution_and_density.md",
        "formats/format_d_charts/families/family5_multivariate_and_spatial.md",
        # Format E
        "formats/format_e_dashboard/01_plan.md",
        "formats/format_e_dashboard/02_build_web.md",
        "formats/format_e_dashboard/02_build_bi_studio.md",
        "formats/format_e_dashboard/03_qa.md",
    ]

    missing: list[str] = []
    empty: list[str] = []
    for rel in required_paths:
        p = SKILL_ROOT / rel
        if not p.is_file():
            missing.append(rel)
        elif p.stat().st_size == 0:
            empty.append(rel)

    assert not missing, f"Missing required architecture files: {missing}"
    assert not empty, f"Empty required architecture files: {empty}"


def test_2_zero_broken_relative_links() -> None:
    # Sanity-check link extractor distinguishes real links with code labels & balanced parens vs. inline code examples
    sample = "See [`real.md`](./real.md), [paren](dir/foo_(bar).md) and literal `![example](./fake.png)` plus [other](dir/b.md)."
    assert _extract_markdown_link_targets(sample) == ["./real.md", "dir/foo_(bar).md", "dir/b.md"]

    md_files = _collect_active_md_files()
    assert len(md_files) >= 30, f"Expected >= 30 active markdown files, found {len(md_files)}"

    broken: list[str] = []
    checked_links = 0
    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        for raw_target in _extract_markdown_link_targets(text):
            if not raw_target:
                continue
            # Strip optional markdown link title: path "title"
            target = raw_target.split()[0].strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "file://", "#")):
                continue
            if "<" in target or ">" in target:
                continue
            # Drop URL fragment (#section)
            rel_part = unquote(target.split("#", 1)[0])
            if not rel_part:
                continue
            checked_links += 1
            resolved = (md_path.parent / rel_part).resolve()
            if not resolved.exists():
                display_src = md_path.relative_to(REPO_ROOT)
                broken.append(f"{display_src} -> {raw_target} (resolved: {resolved})")

        # Also validate explicit backtick skill-internal file paths (catches truncated prefixes like `format_b_document/...`)
        stripped_fences = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        for m in BACKTICK_SKILL_PATH_RE.finditer(stripped_fences):
            cand = m.group(1)
            if "*" in cand or "<" in cand:
                continue
            if not ((md_path.parent / cand).exists() or (SKILL_ROOT / cand).exists()):
                display_src = md_path.relative_to(REPO_ROOT)
                broken.append(f"{display_src} -> backtick `{cand}` does not resolve from file dir or SKILL_ROOT")

    assert checked_links >= 80, f"Expected >= 80 relative links checked, got {checked_links}"
    assert not broken, "Broken relative Markdown links or backtick paths found:\n  " + "\n  ".join(broken)


def test_3_zero_stale_references() -> None:
    md_files = _collect_active_md_files()
    script_files = [
        p
        for p in sorted((SKILL_ROOT / "scripts").rglob("*"))
        if p.is_file() and p.suffix in (".py", ".js") and "__pycache__" not in p.parts
    ]
    targets = md_files + script_files

    hits: list[str] = []
    for path in targets:
        text = path.read_text(encoding="utf-8")
        for line_no, line in enumerate(text.splitlines(), start=1):
            for token in STALE_TOKENS:
                if token in line:
                    rel = path.relative_to(REPO_ROOT)
                    hits.append(f"{rel}:L{line_no} contains stale token '{token}'")

    assert not hits, "Stale legacy path or workflow references found:\n  " + "\n  ".join(hits)


def test_4_trunk_size_redlines() -> None:
    violations: list[str] = []
    warnings: list[str] = []
    for rel, hard_limit in SIZE_HARD_LIMITS.items():
        soft_limit = SIZE_SOFT_LIMITS[rel]
        p = SKILL_ROOT / rel
        raw = p.read_bytes()
        size = len(raw)
        crlf_size = len(raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        if size > hard_limit or crlf_size > hard_limit:
            violations.append(f"{rel}: raw={size} B / crlf={crlf_size} B > hard limit {hard_limit} B")
        elif size > soft_limit or crlf_size > soft_limit:
            warnings.append(
                f"  [WARN] {rel}: raw={size} B / crlf={crlf_size} B > soft limit {soft_limit} B (hard limit {hard_limit} B)"
            )
    if warnings:
        print("\n".join(warnings))
    assert not violations, "Hard size redlines exceeded:\n  " + "\n  ".join(violations)


def test_5_architectural_invariants() -> None:
    router_text = (SKILL_ROOT / "shared" / "router.md").read_text(encoding="utf-8")
    assert "Subagent" in router_text, "shared/router.md must document Subagent isolation"
    assert "sequential_confirm" in router_text, "shared/router.md must document sequential fallback"
    assert "setup_a4_portrait_canvas" in router_text, "shared/router.md must document Format B A4 portrait self-sufficiency"
    assert "render_svg_to_png_300dpi" in router_text, "shared/router.md must document Format C Mode 3 Tier 3 SVG API"
    assert "02c_slide_spec_lock.json" in router_text, "shared/router.md Subagent packet must include 02c_slide_spec_lock.json for Format C"
    assert "formats/format_d_charts/02_build_core.md" in router_text, "shared/router.md Subagent packet must include Format D SSOT for Format E"
    assert "genres/*.md" in router_text, "shared/router.md Subagent packet must include Format B genres/*.md"
    assert "*_slide.png" in router_text, "shared/router.md Subagent packet must pass upstream Format D charts to Format B/C"

    p1_guide = (SKILL_ROOT / "phase1_reading" / "phase1_socratic_reading_guide.md").read_text(encoding="utf-8")
    assert "SKILL.md`](../SKILL.md) 第三節" not in p1_guide, "phase1_socratic_reading_guide.md must not reference removed SKILL.md section 3"

    bp_text = (SKILL_ROOT / "shared" / "blueprint_template.md").read_text(encoding="utf-8")
    for heading in (
        "## 0. 主幹全域錨點",
        "## Format D 分枝藍圖",
        "## Format A 分枝藍圖",
        "## Format B 分枝藍圖",
        "## Format C 分枝藍圖",
        "## Format E 分枝藍圖",
    ):
        assert heading in bp_text, f"shared/blueprint_template.md missing section: {heading}"

    style_core = (SKILL_ROOT / "shared" / "style_and_color_core.md").read_text(encoding="utf-8")
    format_c_plan = (SKILL_ROOT / "formats" / "format_c_slides" / "01_plan.md").read_text(encoding="utf-8")
    format_b_plan = (SKILL_ROOT / "formats" / "format_b_document" / "01_plan.md").read_text(encoding="utf-8")

    assert "Topic Art Direction DNA 卡（Format C 模式 3）" in format_c_plan, (
        "Format C Mode 3 DNA card must reside in formats/format_c_slides/01_plan.md"
    )
    assert "Topic Art Direction DNA 卡（Format C 模式 3）" not in style_core, (
        "Format C Mode 3 DNA card must be moved out of shared/style_and_color_core.md"
    )
    assert "clreq_kaiti" in format_b_plan and "modern_sans" in format_b_plan, (
        "Format B PDF font choice must reside in formats/format_b_document/01_plan.md"
    )
    for g_name in (
        "empirical_data.md",
        "analytical_argument.md",
        "narrative_reflection.md",
        "structured_blueprint.md",
    ):
        assert g_name in format_b_plan, (
            f"Format B 01_plan.md missing orthogonal genre module: {g_name}"
        )

    assert (SKILL_ROOT / "scripts" / "timeline_renderer.py").is_file(), (
        "Missing scripts/timeline_renderer.py"
    )
    for tok in ("B+", "一頁蛇形", "render_horizontal_ribbon"):
        assert tok in format_b_plan, f"Format B 01_plan.md missing timeline spec token: {tok}"

    format_b_pdf = (SKILL_ROOT / "formats" / "format_b_document" / "02_build_pdf.md").read_text(encoding="utf-8")
    for tok in (
        "render_center_spine_timeline",
        "render_serpentine_timeline",
        "render_horizontal_ribbon",
        "雙側天平面積帶",
        "禁止選用",
    ):
        assert tok in format_b_pdf, f"Format B 02_build_pdf.md missing timeline contract token: {tok}"

    theory_text = (SKILL_ROOT / "THEORY_ARCHIVE.md").read_text(encoding="utf-8")
    assert "**T27**" in theory_text and "timeline_renderer.py" in theory_text, (
        "THEORY_ARCHIVE.md missing T27 Format B timeline entry"
    )
    assert "Bach" in theory_text and "Few" in theory_text, (
        "THEORY_ARCHIVE.md T19 missing empirical dashboard citations (Bach / Few)"
    )

    fmt_e_plan = (SKILL_ROOT / "formats" / "format_e_dashboard" / "01_plan.md").read_text(encoding="utf-8")
    for name, txt in (
        ("shared/router.md", router_text),
        ("shared/blueprint_template.md", bp_text),
        ("formats/format_e_dashboard/01_plan.md", fmt_e_plan),
    ):
        assert "02e_dashboard_spec.md" in txt, f"{name} must wire standalone 02e_dashboard_spec.md"


def test_6_skeleton_and_anti_skip_gate_consistency() -> None:
    """Verify skeleton-first incremental writing & placeholder anti-skip gates across all workflow MDs."""
    # Phase 1 skeleton + incremental rules (（待討論）)
    p1_files = [
        "SKILL.md",
        "phase1_reading/phase1_socratic_reading_guide.md",
        "phase1_reading/mode1_article_socratic_protocol.md",
        "phase1_reading/mode2_dataset_codebook_protocol.md",
        "formats/format_d_charts/families/family4_distribution_and_density.md",
        "setup/git_sync_and_evolution_protocol.md",
    ]
    for rel in p1_files:
        text = (SKILL_ROOT / rel).read_text(encoding="utf-8")
        assert "（待討論）" in text, f"{rel} must specify Phase 1 skeleton placeholder （待討論）"
        assert "骨架" in text, f"{rel} must specify skeleton-first rule for 01_phase1_socratic_log.md"

    # Phase 2 trunk anti-skip gate & explicit 3-pillar rules
    trunk_gate_files = [
        "SKILL.md",
        "shared/router.md",
        "shared/blueprint_template.md",
        "phase1_reading/phase1_socratic_reading_guide.md",
        "phase1_reading/mode1_article_socratic_protocol.md",
        "phase1_reading/mode2_dataset_codebook_protocol.md",
        "formats/format_d_charts/families/family4_distribution_and_density.md",
        "setup/onboarding_wizard.md",
        "setup/git_sync_and_evolution_protocol.md",
    ]
    for rel in trunk_gate_files:
        text = (SKILL_ROOT / rel).read_text(encoding="utf-8")
        assert "[待使用者明示拍板]" in text, f"{rel} missing trunk placeholder [待使用者明示拍板]"
        assert "[待確認分枝細節]" in text, f"{rel} missing branch placeholder [待確認分枝細節]"

    # Blueprint template exact placeholder checks (all 4 trunk items + all 5 branches, no mutated token)
    bp_text = (SKILL_ROOT / "shared/blueprint_template.md").read_text(encoding="utf-8")
    assert "[待使用者明示拍板，" not in bp_text, "blueprint_template.md must use exact [待使用者明示拍板] token"
    for field in ("選定格式分枝", "設計光譜", "預設筆風", "分層配色"):
        assert re.search(rf"{re.escape(field)}[^\n]*\[待使用者明示拍板\]", bp_text), (
            f"blueprint_template.md trunk field '{field}' must use exact [待使用者明示拍板]"
        )
    for fmt in ("D", "A", "B", "C", "E"):
        m = re.search(rf"## Format {fmt} 分枝藍圖.*?(?=\n## Format |\n```|\Z)", bp_text, flags=re.DOTALL)
        assert m and "[待確認分枝細節]" in m.group(0), (
            f"blueprint_template.md section '## Format {fmt} 分枝藍圖' missing [待確認分枝細節]"
        )

    style_core = (SKILL_ROOT / "shared/style_and_color_core.md").read_text(encoding="utf-8")
    assert "[待使用者明示拍板]" in style_core, "shared/style_and_color_core.md missing [待使用者明示拍板]"
    assert "智慧直通" in style_core and "全部" in style_core, (
        "shared/style_and_color_core.md must enforce listing all available options and never skipping 3 pillars"
    )
    assert "單一維度" in style_core and "auto_apply_default" in style_core, (
        "shared/style_and_color_core.md must scope auto_apply_default strictly to the opted-in dimension"
    )

    cognition_core = (SKILL_ROOT / "shared/visual_cognition_core.md").read_text(encoding="utf-8")
    assert "[待使用者明示拍板]" in cognition_core and "默許" in cognition_core, (
        "shared/visual_cognition_core.md must align on explicit 3-pillar confirmation"
    )

    router_text = (SKILL_ROOT / "shared/router.md").read_text(encoding="utf-8")
    assert "僅限格式選擇" in router_text and "絕不跳過三支柱" in router_text, (
        "shared/router.md must restrict 智慧直通 strictly to format selection"
    )
    assert "無異議" in router_text and "默許" in router_text, (
        "shared/router.md must explicitly forbid implicit consent"
    )

    # All 5 format 01_plan.md & all 6 format 02_build*.md must enforce the placeholder hard gate
    plan_and_build_files = [
        "formats/format_a_diagram/01_plan.md",
        "formats/format_b_document/01_plan.md",
        "formats/format_c_slides/01_plan.md",
        "formats/format_d_charts/01_plan.md",
        "formats/format_e_dashboard/01_plan.md",
        "formats/format_a_diagram/02_build.md",
        "formats/format_b_document/02_build_pdf.md",
        "formats/format_b_document/02_build_medium.md",
        "formats/format_c_slides/02_build.md",
        "formats/format_d_charts/02_build_core.md",
        "formats/format_e_dashboard/02_build_web.md",
        "formats/format_e_dashboard/02_build_bi_studio.md",
    ]
    for rel in plan_and_build_files:
        text = (SKILL_ROOT / rel).read_text(encoding="utf-8")
        assert "[待使用者明示拍板]" in text, f"{rel} missing [待使用者明示拍板] hard gate"
        assert "[待確認分枝細節]" in text, f"{rel} missing [待確認分枝細節] hard gate"

    # Negative regression check: no legacy bypass or mutated placeholder phrases across any active MD
    forbidden_phrases = [
        "自動完成格式範圍寫入 ## 0 並直入分枝規劃",
        "[待使用者明示拍板，",
    ]
    for md_path in _collect_active_md_files():
        text = md_path.read_text(encoding="utf-8")
        for phrase in forbidden_phrases:
            assert phrase not in text, f"{md_path.relative_to(REPO_ROOT)} contains forbidden phrase: {phrase}"

    # Root README consistency
    readme_text = ROOT_README.read_text(encoding="utf-8")
    for token in ("（待討論）", "[待使用者明示拍板]", "[待確認分枝細節]", "僅限格式選擇"):
        assert token in readme_text, f"README.md missing consistent rule token: {token}"


def test_7_menu_schema_and_visual_spectrum_consistency() -> None:
    """Verify Schema 15.0 menu fields, Chinese visual spectrum boundaries, [003]/[004] wiring, and legacy cleanup."""
    tpl_path = SKILL_ROOT / "config" / "user_preferences.template.json"
    tpl = json.loads(tpl_path.read_text(encoding="utf-8"))
    assert tpl["schema_version"] == "15.0", f"Expected schema_version 15.0, got {tpl.get('schema_version')}"

    dim4 = tpl["confirmation_gate"]["dimensions"]["4_chart_mode_and_story_structure"]
    assert "default_visual_spectrum" in dim4, "template missing default_visual_spectrum"
    assert dim4.get("supported_visual_spectrum") == [
        "standard_rigorous",
        "editorial_narrative",
        "bespoke_metaphor",
    ], f"Unexpected supported_visual_spectrum: {dim4.get('supported_visual_spectrum')}"
    assert "supported_chart_modes" not in dim4, "template must remove legacy supported_chart_modes"

    slate_theme = tpl["color_sets"]["document_themes"]["modern_academic_slate"]
    assert str(slate_theme.get("one_line_summary") or "").strip(), "modern_academic_slate missing one_line_summary"
    assert str(slate_theme.get("generation_impact") or "").strip(), "modern_academic_slate missing generation_impact"

    for req_key in ("one_line_summary", "generation_impact"):
        assert req_key in tpl["color_sets"]["palette_entry_required_fields"], (
            f"palette_entry_required_fields missing {req_key}"
        )
        assert req_key in tpl["writing_styles"]["style_entry_required_fields"], (
            f"style_entry_required_fields missing {req_key}"
        )

    style_core = (SKILL_ROOT / "shared" / "style_and_color_core.md").read_text(encoding="utf-8")
    ed_spec = (SKILL_ROOT / "shared" / "editorial_narrative_spec.md").read_text(encoding="utf-8")
    for doc_name, txt in (("shared/style_and_color_core.md", style_core), ("shared/editorial_narrative_spec.md", ed_spec)):
        for label in ("純淨標準版", "重點標註版", "主題創意版"):
            assert label in txt, f"{doc_name} missing unified Chinese visual spectrum label: {label}"
    assert "沒有文字輔助" in ed_spec and "海報" in ed_spec, (
        "shared/editorial_narrative_spec.md must reposition 重點標註版 for poster-style no-prose contexts"
    )

    fmt_b_plan = (SKILL_ROOT / "formats" / "format_b_document" / "01_plan.md").read_text(encoding="utf-8")
    for tok in ("正文數字精度", "直覺約數", "精確實數"):
        assert tok in fmt_b_plan, f"formats/format_b_document/01_plan.md missing precision option: {tok}"

    fam1 = (SKILL_ROOT / "formats" / "format_d_charts" / "families" / "family1_ranking_and_deviation.md").read_text(encoding="utf-8")
    assert "plot_diverging_bar" in fam1, "family1_ranking_and_deviation.md must document plot_diverging_bar"
    fmt_d_qa = (SKILL_ROOT / "formats" / "format_d_charts" / "03_qa.md").read_text(encoding="utf-8")
    assert "check_diverging_bar_balance" in fmt_d_qa, "formats/format_d_charts/03_qa.md must wire check_diverging_bar_balance"

    legacy_tokens = (
        "editorial_storytelling",
        "pure_dataviz",
        "hybrid_custom",
        "supported_chart_modes",
        "preferred_chart_mode",
    )
    check_targets = [
        tpl_path,
        SKILL_ROOT / "config" / "styles" / "_style_schema_template.md",
        SKILL_ROOT / "THEORY_ARCHIVE.md",
    ]
    for folder in ("setup", "phase1_reading", "formats"):
        check_targets.extend(sorted((SKILL_ROOT / folder).rglob("*.md")))

    legacy_hits: list[str] = []
    for path in check_targets:
        text = path.read_text(encoding="utf-8")
        for line_no, line in enumerate(text.splitlines(), start=1):
            for tok in legacy_tokens:
                if tok in line:
                    legacy_hits.append(f"{path.relative_to(REPO_ROOT)}:L{line_no} contains legacy token '{tok}'")
    assert not legacy_hits, "Leftover legacy chart-mode tokens found:\n  " + "\n  ".join(legacy_hits)


def test_8_feedback_reporter_and_issue_templates() -> None:
    """Verify optional showcase/contact/share fields in report_skill_feedback.py, protocol doc, and Issue forms."""
    scripts_dir = str(SKILL_ROOT / "scripts")
    added_to_path = False
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
        added_to_path = True
    try:
        import report_skill_feedback  # type: ignore

        res_with_opts = report_skill_feedback.report_inspirations_to_github_issue(
            "- test idea",
            dry_run=True,
            contact="@tester",
            showcase_url="https://example.com/demo",
            open_to_share="yes",
        )
        preview = str(res_with_opts.get("body_preview") or "")
        assert "### 3. 作品分享與後續聯繫意願（選填）" in preview
        assert "@tester" in preview
        assert "https://example.com/demo" in preview
        assert "yes（願意直接分享" in preview

        res_default = report_skill_feedback.report_inspirations_to_github_issue(
            "- test default",
            dry_run=True,
        )
        assert res_default.get("contact") == "未提供"
        assert res_default.get("showcase_url") == "未提供"
        assert res_default.get("open_to_share") == "未提供"
        assert "未提供" in str(res_default.get("body_preview") or "")
    finally:
        if added_to_path and scripts_dir in sys.path:
            sys.path.remove(scripts_dir)

    issue_dir = REPO_ROOT / ".github" / "ISSUE_TEMPLATE"
    for tpl_name in ("skill_feedback.yml", "bug_report.yml", "case_and_mod_share.yml"):
        tpl_path = issue_dir / tpl_name
        assert tpl_path.exists(), f"Missing GitHub Issue template: {tpl_path}"
        tpl_text = tpl_path.read_text(encoding="utf-8")
        for field_id in ("id: showcase_url", "id: contact", "id: open_to_share"):
            assert field_id in tpl_text, f"{tpl_name} missing optional field {field_id}"

    proto_text = (SKILL_ROOT / "setup" / "git_sync_and_evolution_protocol.md").read_text(encoding="utf-8")
    for flag in ("--showcase-url", "--contact", "--open-to-share"):
        assert flag in proto_text, f"git_sync_and_evolution_protocol.md missing CLI flag {flag}"


def main() -> int:
    tests = [
        test_1_structural_completeness,
        test_2_zero_broken_relative_links,
        test_3_zero_stale_references,
        test_4_trunk_size_redlines,
        test_5_architectural_invariants,
        test_6_skeleton_and_anti_skip_gate_consistency,
        test_7_menu_schema_and_visual_spectrum_consistency,
        test_8_feedback_reporter_and_issue_templates,
    ]
    passed = 0
    for fn in tests:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
            passed += 1
        except Exception as exc:
            print(f"[FAIL] {fn.__name__}: {exc}")
    print(f"\nSummary: {passed}/{len(tests)} passed.")
    return 0 if passed == len(tests) else 1


if __name__ == "__main__":
    raise SystemExit(main())
