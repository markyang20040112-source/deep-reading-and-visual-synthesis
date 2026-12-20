"""
Self-contained test suite for Format E `verify_dashboard_bundle` in `verify_visual_outputs.py`.
Run with: python tests/test_dashboard_bundle.py
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
SKILL_DIR = TESTS_DIR.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from verify_visual_outputs import verify_dashboard_bundle, verify_dashboard_spec
import dashboard_engine


def _create_valid_bundle(root: Path) -> None:
    (root / "css").mkdir(parents=True, exist_ok=True)
    (root / "js").mkdir(parents=True, exist_ok=True)
    (root / "data").mkdir(parents=True, exist_ok=True)

    (root / "index.html").write_text(
        '<!DOCTYPE html><html><head><link rel="stylesheet" href="./css/style.css"></head>'
        '<body><script src="./js/gephi_palette.js"></script>'
        '<script src="./data/x_data.js"></script>'
        '<script src="./js/dashboard.js"></script></body></html>\n',
        encoding="utf-8",
    )
    (root / "css/style.css").write_text(
        ":root { --color-cat-1: #0284C7; }\n"
        ".kpi-value { font-variant-numeric: tabular-nums; }\n",
        encoding="utf-8",
    )
    (root / "js/gephi_palette.js").write_text("window.GephiPalette = {};\n", encoding="utf-8")
    (root / "js/dashboard.js").write_text("console.log('ready');\n", encoding="utf-8")
    (root / "data/x_data.js").write_text("window.DASHBOARD_DATA = [];\n", encoding="utf-8")
    (root / "data/x_data.json").write_text("[]\n", encoding="utf-8")
    (root / ".nojekyll").write_text("", encoding="utf-8")
    (root / "README.md").write_text("# Dashboard\n", encoding="utf-8")
    (root / ".gitignore").write_text(
        ".DS_Store\nThumbs.db\n.netlify/\n.wrangler/\n",
        encoding="utf-8",
    )


def test_1_valid_bundle_passes() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "dash"
        _create_valid_bundle(d)
        res = verify_dashboard_bundle(str(d))
        assert res["passed"], f"Expected valid bundle to pass, got issues: {res['issues']}"
        assert res["issues"] == []


def test_2_missing_wrangler_in_gitignore_fails() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "dash"
        _create_valid_bundle(d)
        (d / ".gitignore").write_text(".DS_Store\n.netlify/\n", encoding="utf-8")
        res = verify_dashboard_bundle(str(d))
        assert not res["passed"], "Expected bundle missing .wrangler/ to fail"
        assert any(".wrangler" in issue for issue in res["issues"]), (
            f"Expected .wrangler mention in issues, got: {res['issues']}"
        )


def test_3_nested_git_dir_fails() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "dash"
        _create_valid_bundle(d)
        (d / ".git").mkdir()
        res = verify_dashboard_bundle(str(d))
        assert not res["passed"], "Expected bundle with .git directory to fail"
        assert any(".git" in issue and "git subtree split" in issue for issue in res["issues"]), (
            f"Expected updated nested .git guidance in issues, got: {res['issues']}"
        )


def test_4_google_sheets_live_rejects_stale_local_fallback() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "live_dash"
        (d / "css").mkdir(parents=True)
        (d / "js").mkdir(parents=True)
        (d / "index.html").write_text(
            '<!DOCTYPE html><html><head><link rel="stylesheet" href="./css/style.css"></head>'
            '<body><div role="alert" class="connection-error" hidden>連線失敗，暫不顯示圖表。</div>'
            '<div data-component-id="A1"></div>'
            '<script src="./js/gephi_palette.js"></script>'
            '<script src="./js/config.js"></script>'
            '<script src="./js/dashboard.js"></script></body></html>\n',
            encoding="utf-8",
        )
        (d / "css/style.css").write_text(
            ":root { --color-cat-1: #0284C7; }\n"
            ".kpi-value { font-variant-numeric: tabular-nums; }\n",
            encoding="utf-8",
        )
        (d / "js/gephi_palette.js").write_text("window.GephiPalette = {};\n", encoding="utf-8")
        dashboard_engine.build_google_sheets_config(
            "1AbCdEfGhIjKlMnOpQrStUvWxYz_123456",
            ["Sheet1"],
            ga4_measurement_id="",
            out_js_path=str(d / "js/config.js"),
        )
        (d / "js/dashboard.js").write_text(
            "console.log('live', window.DASHBOARD_CONFIG.SHEET_CSV_URLS);\n",
            encoding="utf-8",
        )
        (d / ".nojekyll").write_text("", encoding="utf-8")
        (d / "README.md").write_text("# Live Dashboard\n", encoding="utf-8")
        (d / ".gitignore").write_text(".DS_Store\nThumbs.db\n.netlify/\n.wrangler/\n", encoding="utf-8")

        res_ok = verify_dashboard_bundle(str(d), data_mode="google_sheets_live")
        assert res_ok["passed"], f"Expected valid google_sheets_live bundle to pass, got: {res_ok['issues']}"

        # Adding a stale local fallback data file must FAIL in google_sheets_live mode
        (d / "data").mkdir()
        (d / "data/x_data.js").write_text("window.DASHBOARD_DATA = [];\n", encoding="utf-8")
        res_bad = verify_dashboard_bundle(str(d), data_mode="google_sheets_live")
        assert not res_bad["passed"], "Expected google_sheets_live bundle with local data/*_data.js fallback to fail"


def test_5_verify_dashboard_spec_passes_and_fails() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        good_spec = Path(tmp) / "02e_dashboard_spec.md"
        good_spec.write_text(
            "# Dashboard Spec\n\n"
            + "\n\n".join(
                [
                    "## 0. 實作指令\n遵循本規格。",
                    "## 1. 目的受眾\n一般大眾，B 策略追蹤型。",
                    "## 2. 資料契約\n`google_sheets_live` 零舊備胎。",
                    "## 3. 指標公式\n官方加權平均，禁止 sum(totalUsers)。",
                    "## 4. 元件清單\n| ID | 名稱 |\n| :--- | :--- |\n| `A1` | 總覽卡 |",
                    "## 5. 線框版型\n內容卡片 75%，結構留白 25%。",
                    "## 6. 互動反應矩陣\n| ID | 年度 |\n| :--- | :--- |\n| `A1` | Filter（重算） |",
                    "## 7. 技術要求\n純靜態 HTML/CSS/JS。",
                    "## 8. 驗收測試\n桌機 1280px 與手機 390px。",
                    "## 9. 已決事項\n全數核准。",
                    "## 10. 交付清單\nindex.html。",
                ]
            ),
            encoding="utf-8",
        )
        res_good = verify_dashboard_spec(str(good_spec))
        assert res_good["passed"], f"Expected valid 10-section spec to pass, got: {res_good['issues']}"

        bad_spec = Path(tmp) / "bad_spec.md"
        bad_spec.write_text(
            "## 0. 指令\nTBD\n## 4. 元件清單\n| ID | 名稱 |\n| :--- | :--- |\n| `A1` | 總覽 |\n"
            "## 6. 互動\n無表格\n",
            encoding="utf-8",
        )
        res_bad = verify_dashboard_spec(str(bad_spec))
        assert not res_bad["passed"], "Expected incomplete spec with TBD to fail"
        assert len(res_bad["issues"]) >= 2


def test_6_dashboard_engine_contract_demo_and_looker() -> None:
    bad_contract = {
        "title": "Bad GA4",
        "contract_mode": "event_tracking",
        "data_availability": "documentation_only",
        "grain": "date x page",
        "primary_key": ["date", "page_name"],
        "metrics": [{"name": "totalUsers", "aggregation": "SUM"}],
        "funnels": [{"name": "install", "platform_coverage_gaps": ["ios_manual"], "allow_naive_overall_rate": True}],
    }
    res_bad = dashboard_engine.audit_data_contract(bad_contract)
    assert not res_bad["passed"] and len(res_bad["issues"]) >= 2

    good_contract = {
        "title": "Good Tracking",
        "contract_mode": "event_tracking",
        "data_availability": "documentation_only",
        "grain": "date x event x platform",
        "primary_key": ["date", "event_name", "install_platform"],
        "metrics": [
            {"name": "totalUsers", "aggregation": "DEDUP_ESTIMATE", "additive": False},
            {"name": "eventCount", "aggregation": "SUM", "additive": True},
        ],
        "dimensions": [{"name": "install_platform", "effective_from": "2026-09-04", "backfill": False}],
        "funnels": [{"name": "install", "platform_coverage_gaps": ["ios_manual"], "stratify_by": ["install_platform"], "allow_naive_overall_rate": False}],
    }
    res_good = dashboard_engine.audit_data_contract(good_contract)
    assert res_good["passed"], f"Expected good contract to pass, got: {res_good['issues']}"

    with tempfile.TemporaryDirectory() as tmp:
        demo = dashboard_engine.generate_constrained_demo_data(good_contract, tmp, prefix="unit", seed=7, days=5)
        assert demo["ok"] and demo["is_synthetic_demo"] and demo["row_count"] > 0
        assert Path(demo["json_path"]).is_file() and Path(demo["js_path"]).is_file()

        looker = dashboard_engine.export_looker_studio_blueprint(
            {
                "title": "Unit Looker",
                "controls": ["Year", "Region"],
                "components": [
                    {"id": "A1", "reactions": {"Year": "Filter", "Region": "Unchanged"}},
                    {"id": "A2", "reactions": {"Year": "Filter", "Region": "Filter"}},
                ],
            },
            out_md_path=str(Path(tmp) / "looker.md"),
        )
        assert Path(tmp, "looker.md").is_file()
        assert len(looker["page_level_controls"]) == 1 and len(looker["group_level_controls"]) == 1


def main() -> int:
    tests = [
        test_1_valid_bundle_passes,
        test_2_missing_wrangler_in_gitignore_fails,
        test_3_nested_git_dir_fails,
        test_4_google_sheets_live_rejects_stale_local_fallback,
        test_5_verify_dashboard_spec_passes_and_fails,
        test_6_dashboard_engine_contract_demo_and_looker,
    ]
    for fn in tests:
        fn()
        print(f"  [PASS] {fn.__name__}")
    print(f"All {len(tests)} dashboard bundle tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
