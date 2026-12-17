"""
End-to-end health check for `pdf_report_engine.py`:
- Short vs. long table classification (`<= 5` vs. `> 5` body rows).
- Multi-pass adaptive `<h2>` pagination reusing a single Playwright browser instance.
- Temporary `_tmp_report_*.html` cleanup verification.
Run with: python tests/test_pdf_pipeline.py
"""

from __future__ import annotations

import re
import sys
import tempfile
import time
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
SKILL_DIR = TESTS_DIR.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import pdf_report_engine as pre
import timeline_renderer as tr
import verify_visual_outputs as vvo


def test_1_short_and_long_table_rules() -> None:
    rows_short = "".join(f"<tr><td>S{i}</td><td>{i * 10}</td></tr>" for i in range(3))
    rows_long = "".join(f"<tr><td>L{i}</td><td>{i * 10}</td></tr>" for i in range(8))
    html_src = (
        f"<table><thead><tr><th>A</th><th>B</th></tr></thead><tbody>{rows_short}</tbody></table>"
        f"<table><thead><tr><th>A</th><th>B</th></tr></thead><tbody>{rows_long}</tbody></table>"
    )
    out = pre.apply_content_adaptive_rules(html_src)
    assert "table-short" in out, "Expected <=5-row table to receive class 'table-short'"
    assert "table-long" in out, "Expected >5-row table to receive class 'table-long'"


def test_2_adaptive_pagination_and_single_browser_reuse() -> None:
    rows_short = "".join(f"<tr><td>短列{i}</td><td>{i + 1}</td></tr>" for i in range(3))
    rows_long = "".join(f"<tr><td>長列{i}</td><td>{(i + 1) * 15}</td></tr>" for i in range(9))
    filler = "".join(
        f"<p>第 {i} 段實證摘要文字，用來自然填滿第一頁的可列印垂直高度，"
        "確保後方章節標題落在頁底剩餘空間低於門檻的位置，進而觸發自適應換頁。</p>"
        for i in range(19)
    )
    body_html = f"""
    <h1>Format B 自適應分頁端到端測試報告</h1>
    <h2>一、第一章短表與長表分流</h2>
    <table><thead><tr><th>項目</th><th>數值</th></tr></thead><tbody>{rows_short}</tbody></table>
    <table><thead><tr><th>項目</th><th>數值</th></tr></thead><tbody>{rows_long}</tbody></table>
    {filler}
    <h2>二、第二章接近頁底應自動換頁</h2>
    <p>第二章核心分析正文段落，確認標題與內容未被切斷。</p>
    <h2>三、第三章接續章節</h2>
    <p>第三章結論與建議。</p>
    """

    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        out_pdf = out_dir / "adaptive_test_report.pdf"
        t0 = time.perf_counter()
        diag = pre.compile_adaptive_report_pdf(
            title="Format B 端到端測試",
            body_html=body_html,
            output_pdf_path=str(out_pdf),
            genre="memo",
            return_diagnostics=True,
        )
        elapsed = time.perf_counter() - t0

        assert out_pdf.is_file() and out_pdf.stat().st_size > 1024
        assert diag["total_pages"] >= 2, f"Expected >=2 pages, got {diag['total_pages']}"
        assert len(diag["break_indices"]) >= 1, f"Expected at least 1 adaptive h2 break, got {diag}"
        leftover_tmp = list(out_dir.glob("_tmp_report_*.html"))
        assert not leftover_tmp, f"Temporary HTML files not cleaned up: {leftover_tmp}"
        print(
            f"  [INFO] PDF compiled in {elapsed:.2f}s | pages={diag['total_pages']} | "
            f"passes={diag['passes']} | breaks={diag['break_indices']}"
        )


def test_3_medium_verifier_flexible_bounds() -> None:
    long_body = "# 測試文章\n\n" + ("實證數據與結構脈絡分析段落。" * 160)
    assert len(long_body) > 1600

    # Default call: no hardcoded 1600-word cap and allows 0-chart pure text articles
    res_default = vvo.verify_medium_article_words(long_body)
    assert res_default["passed"], f"Expected default call to pass without hardcoded cap: {res_default}"
    assert res_default["body_words"] > 1600

    # Optional user-specified floor & ceiling
    res_min_fail = vvo.verify_medium_article_words("# 短文\n\n只有幾句話。", min_body_words=200)
    assert not res_min_fail["passed"] and any("低於" in x for x in res_min_fail["issues"])

    res_min_pass = vvo.verify_medium_article_words(long_body, min_body_words=1000)
    assert res_min_pass["passed"]

    res_max_fail = vvo.verify_medium_article_words(long_body, max_body_words=1200)
    assert not res_max_fail["passed"] and any("超過" in x for x in res_max_fail["issues"])

    # Footer separation and banned HTML / table / fake source checks still hold
    with_footer = f"{long_body}\n\n---\n\n### 註\n官方來源：教育部統計處"
    res_footer = vvo.verify_medium_article_words(with_footer)
    assert res_footer["passed"]
    assert res_footer["footer_words"] > 0 and res_footer["body_words"] < res_footer["total_words"]

    bad_html = "# 標題\n\n<div>不支援</div>\n\n---\n\n資料來源：資料說明書"
    res_bad = vvo.verify_medium_article_words(bad_html)
    assert not res_bad["passed"] and len(res_bad["issues"]) >= 2


def test_4_medium_precision_and_citation_checks() -> None:
    # 1) Unrounded decimals/amounts trigger precision warning under default intuitive mode
    unrounded_md = (
        "# 預算解析\n\n"
        "今年度執行率高達 57.75%，核定金額為 123.45 億元，單筆補助平均 13,131 元。\n\n"
        "---\n\n### 註\n來源：主計總處\n"
    )
    res_warn = vvo.verify_medium_article_words(unrounded_md)
    assert res_warn["passed"], "Precision warnings should remain non-blocking"
    assert len(res_warn["precision_warnings"]) >= 3, (
        f"Expected precision warnings for 57.75%, 123.45 億元, 13,131 元; got {res_warn['precision_warnings']}"
    )
    assert any("正文數字精度提醒" in w for w in res_warn["warnings"])

    # 2) exact_numbers=True suppresses precision warnings
    res_exact = vvo.verify_medium_article_words(unrounded_md, exact_numbers=True)
    assert res_exact["passed"] and res_exact["precision_warnings"] == []
    assert not any("正文數字精度提醒" in w for w in res_exact["warnings"])

    # 3) Rounded prose produces zero precision warnings even in default mode
    rounded_md = (
        "# 預算解析\n\n"
        "今年度執行率約 58%，核定金額突破 120 億元，單筆補助約 1.3 萬元或 9,500 元。\n\n"
        "---\n\n### 註\n來源：主計總處\n"
    )
    res_clean = vvo.verify_medium_article_words(rounded_md)
    assert res_clean["passed"] and res_clean["precision_warnings"] == []

    # 4) Citation ledger verification: valid vs. orphan [S9]
    with tempfile.TemporaryDirectory() as tmp:
        ledger_p = Path(tmp) / "00_sources_and_citations.md"
        ledger_p.write_text(
            "# 來源帳本\n- [S1] 憲法法庭 112 年憲判字第 1 號\n- [S2] 政府採購法第 22 條\n",
            encoding="utf-8",
        )
        ok_doc = "依憲法法庭判決 [S1] 與政府採購法規定 [S2]。"
        res_ok = vvo.verify_source_citations(ok_doc, str(ledger_p))
        assert res_ok["passed"] and res_ok["orphan_ids"] == []

        bad_doc = "依判決 [S1] 及未建檔推論 [S9]。"
        res_orphan = vvo.verify_source_citations(bad_doc, str(ledger_p))
        assert not res_orphan["passed"] and res_orphan["orphan_ids"] == ["S9"]


def test_5_timeline_renderer_and_pdf_integration() -> None:
    b_items = [
        {"type": "era", "title": "第一階段｜制度形成與外部拉鋸"},
        {
            "kind": "single",
            "year": "2020",
            "side": "left",
            "weight": "context",
            "temp": {"leftPct": 72, "rightPct": 22, "label": "順風鋪陳"},
            "actor": "positive",
            "title": "制度啟動條件",
            "segments": [
                {"actor": "primary", "tag": "主軸", "text": "完成 <strong>基礎架構</strong> 整備。"},
                {"actor": "teal", "tag": "產業", "text": "供應鏈同步調整。"},
            ],
        },
        {
            "kind": "clash",
            "year": "2022",
            "weight": "core",
            "temp": {"leftPct": 48, "rightPct": 58, "label": "攻防升溫"},
            "causal": {"dir": "both", "label": "雙向牽制", "color": "#1B365D"},
            "chapter": "Ch.2",
            "left": {
                "actor": "primary",
                "title": "主動推進防線",
                "segments": [{"actor": "primary", "tag": "主軸", "text": "推出核心方案。"}],
            },
            "right": {
                "actor": "negative",
                "title": "外部反制壓力",
                "segments": [{"actor": "negative", "tag": "對手", "text": "祭出對等限制。"}],
            },
        },
        {
            "kind": "clash",
            "year": "2025",
            "weight": "core",
            "temp": {"leftPct": 64, "rightPct": 34, "label": "補救轉折"},
            "causal": {"dir": "left", "label": "反制見效", "color": "#15803D"},
            "left": {
                "actor": "positive",
                "title": "護欄立法落地",
                "segments": [{"actor": "positive", "tag": "規範", "text": "補齊長期保護條款。"}],
            },
            "right": {
                "actor": "amber",
                "title": "短期摩擦延續",
                "segments": [{"actor": "amber", "tag": "摩擦", "text": "仍存執行爭議。"}],
            },
        },
    ]

    html_b1 = tr.render_center_spine_timeline(b_items, lane_headers=("左有利", "右施壓"))
    html_b2 = tr.render_center_spine_timeline(b_items)
    marker_ids = re.findall(r'id="(tlArr[LR]_\d+)"', html_b1 + html_b2)
    assert len(marker_ids) == 8 and len(set(marker_ids)) == 8, f"Expected 8 unique B+ markers, got {marker_ids}"
    for token in ("temp-wash-left", "temp-wash-right", "causal-pill-box", "核心轉折", "背景脈絡", "<strong>基礎架構</strong>"):
        assert token in html_b1, f"Missing expected B+ token: {token}"

    g_items = [
        {"year": f"Step {i}", "actor": "primary" if i % 2 else "teal", "title": f"單一演進節點 {i}", "desc": "線性推進說明。"}
        for i in range(1, 9)
    ]
    html_g = tr.render_serpentine_timeline(g_items, title="SOP 單一視角演進測試", row_size=4)
    serp_markers = re.findall(r'id="(serpArr_\d+)"', html_g)
    assert len(serp_markers) == 1 and html_g.count("serp-grid-row") == 2

    ribbon_html = tr.render_horizontal_ribbon(
        [
            {"period": "階段一", "title": "起點", "desc": "初始條件", "actor": "primary"},
            {"period": "階段二", "title": "轉折", "desc": "核心推進", "actor": "teal"},
            {"period": "階段三", "title": "收斂", "desc": "定案落地", "actor": "positive"},
        ]
    )
    assert ribbon_html.count("h-step") == 3 and ribbon_html.count("h-arrow") == 2

    body_html = f"""
    <h1>Format B 時間軸引擎整合測試</h1>
    <h2>一、章節階段導覽與 B+ 極性中心軸</h2>
    {ribbon_html}
    {html_b1}
    <h2>二、G 一頁蛇形線性演進軸</h2>
    {html_g}
    """

    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        out_pdf = out_dir / "timeline_integration.pdf"
        diag = pre.compile_adaptive_report_pdf(
            title="Format B 時間軸整合測試",
            body_html=body_html,
            output_pdf_path=str(out_pdf),
            theme="clreq_kaiti",
            genre="synthesis",
            return_diagnostics=True,
        )
        assert out_pdf.is_file() and out_pdf.stat().st_size > 2048
        assert diag["total_pages"] >= 1
        assert not list(out_dir.glob("_tmp_report_*.html"))
        print(f"  [INFO] Timeline PDF compiled | pages={diag['total_pages']} | size={out_pdf.stat().st_size} B")


def main() -> int:
    tests = [
        test_1_short_and_long_table_rules,
        test_2_adaptive_pagination_and_single_browser_reuse,
        test_3_medium_verifier_flexible_bounds,
        test_4_medium_precision_and_citation_checks,
        test_5_timeline_renderer_and_pdf_integration,
    ]
    failed = 0
    for fn in tests:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
        except Exception as exc:
            failed += 1
            print(f"[FAIL] {fn.__name__}: {exc}")
    print(f"\nSummary: {len(tests) - failed}/{len(tests)} passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
