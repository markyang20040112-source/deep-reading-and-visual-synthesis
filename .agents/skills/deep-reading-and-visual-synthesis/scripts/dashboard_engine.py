"""
dashboard_engine.py
Format E Black-Box Engine (Zero External Dependencies — Python stdlib only).

Provides:
1. audit_data_contract(contract) -> dict
   - Supports `contract_mode`: 'tabular' | 'event_tracking'
   - Supports `data_availability`: 'real_csv' | 'google_sheets_live' | 'documentation_only'
   - Blocks non-additive metric summing (e.g., GA4 totalUsers across pages/dates)
   - Blocks naive unstratified conversion rates on asymmetric funnels (e.g., iOS manual install)
   - Flags non-retroactive custom dimension effective_from cutoffs
   - Checks optional SEO / GSC / GEO-AEO `attribution_schema` extension slot
2. generate_constrained_demo_data(contract, out_dir, prefix='demo', seed=42, days=30) -> dict
   - Deterministic schema-faithful synthetic demo rows with mandatory watermark
   - Enforces totalUsers <= eventCount, funnel monotonicity, iOS manual app_installed==0,
     and '(not set)' before non-retroactive effective_from dates
3. swap_real_data(csv_path, contract, out_dir, dataset_key) -> dict
   - Validates real CSV columns and emits clean dual JS/JSON with `is_synthetic_demo: False`
4. build_google_sheets_config(spreadsheet_id, tabs, ga4_measurement_id='', out_js_path=None, extra=None) -> dict
   - Generates honest live Google Sheets config.js with ZERO stale fallback data
5. export_looker_studio_blueprint(matrix_spec, out_md_path=None) -> dict
   - Classifies Interaction Matrix controls into Page-Level vs. Group-Level Looker Studio filters
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sys
from contextlib import suppress
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import quote

NON_ADDITIVE_NAME_HINTS = (
    "totalusers",
    "activeusers",
    "uniqueusers",
    "users",
    "使用者總數",
    "活躍使用者",
    "不重複使用者",
    "去重人數",
)

DEMO_WATERMARK = "⚠️ 練習用示範模擬資料（非真實觀測值）— 實檔就緒後請執行 swap_real_data 替換"


def _read_csv_safe(csv_path: str) -> tuple[list[str], list[dict[str, str]], str]:
    p = Path(csv_path)
    last_err: Exception | None = None
    for enc in ("utf-8-sig", "utf-8", "cp950", "big5"):
        try:
            text = p.read_text(encoding=enc)
            rows = list(csv.reader(text.splitlines()))
            if not rows:
                raise ValueError("CSV 檔案為空。")
            headers = [h.lstrip("\ufeff").strip() for h in rows[0]]
            records = [
                {headers[i]: (r[i].strip() if i < len(r) else "") for i in range(len(headers))}
                for r in rows[1:]
                if any(cell.strip() for cell in r)
            ]
            return headers, records, enc
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"無法讀取 CSV ({csv_path}): {last_err}")


def audit_data_contract(contract: dict[str, Any]) -> dict[str, Any]:
    """Validate a tabular or event-tracking dashboard data contract against analytical safety guardrails."""
    issues: list[str] = []
    warnings: list[str] = []
    extension_slots_ready: list[str] = []

    if not isinstance(contract, dict):
        return {
            "passed": False,
            "contract_mode": None,
            "data_availability": None,
            "issues": ["資料契約必須為 JSON object。"],
            "warnings": [],
            "extension_slots_ready": [],
            "stats_line": "❌ 資料契約檢查失敗：格式不正確。",
        }

    contract_mode = str(contract.get("contract_mode") or "tabular").strip()
    data_availability = str(contract.get("data_availability") or "real_csv").strip()

    if contract_mode not in ("tabular", "event_tracking"):
        issues.append(f"不支援的 contract_mode：{contract_mode}（僅支援 tabular / event_tracking）。")
    if data_availability not in ("real_csv", "google_sheets_live", "documentation_only"):
        issues.append(
            f"不支援的 data_availability：{data_availability}（僅支援 real_csv / google_sheets_live / documentation_only）。"
        )

    for req_key in ("title", "grain", "primary_key", "metrics"):
        if not contract.get(req_key):
            issues.append(f"資料契約缺少必填欄位：`{req_key}`。")

    metrics = contract.get("metrics") or []
    non_additive_names: set[str] = set()
    for m in metrics:
        if not isinstance(m, dict):
            continue
        m_name = str(m.get("name") or "").strip()
        lower = m_name.lower()
        explicit_non_add = m.get("additive") is False
        hinted_non_add = any(tok in lower for tok in NON_ADDITIVE_NAME_HINTS)
        if explicit_non_add or (contract_mode == "event_tracking" and hinted_non_add and m.get("additive") is not True):
            non_additive_names.add(m_name)
        agg = str(m.get("aggregation") or "").strip().upper()
        if m_name in non_additive_names and agg in ("SUM", "TOTAL", "ADD"):
            issues.append(
                f"不可加總指標誤用：`{m_name}`（去重人數不可跨頁／跨日期相加）設定了 `{agg}` 彙整，請改用 `DEDUP_ESTIMATE` 或停止加總。"
            )

    # Check derived_formulas for naive summing of non-additive metrics
    for df_item in contract.get("derived_formulas") or []:
        f_text = df_item.get("formula", "") if isinstance(df_item, dict) else str(df_item)
        f_name = df_item.get("name", "未命名公式") if isinstance(df_item, dict) else "未命名公式"
        for na_name in non_additive_names:
            pattern = rf"\b(?:sum|Σ)\s*\(?\s*{re.escape(na_name)}\s*\)?"
            if re.search(pattern, f_text, re.IGNORECASE):
                issues.append(
                    f"公式 `{f_name}` 嘗試加總不可加總指標 `{na_name}`（`{f_text}`），會產生重複計數假數字。"
                )

    # Check asymmetric funnels
    for fn in contract.get("funnels") or []:
        if not isinstance(fn, dict):
            continue
        fn_name = str(fn.get("name") or "未命名漏斗")
        gaps = fn.get("platform_coverage_gaps") or []
        stratify = fn.get("stratify_by") or []
        allow_naive = bool(fn.get("allow_naive_overall_rate"))
        if gaps and (allow_naive or not stratify):
            issues.append(
                f"非對稱漏斗風險：`{fn_name}` 存在平台涵蓋落差（{', '.join(map(str, gaps))}），"
                "嚴禁未分層直接計算全平台總轉換率（請設定 `stratify_by` 並將 `allow_naive_overall_rate` 設為 `false`）。"
            )

    # Check non-retroactive custom dimension effective_from cutoffs
    for dim in contract.get("dimensions") or []:
        if not isinstance(dim, dict):
            continue
        eff = dim.get("effective_from")
        if eff and dim.get("backfill") is False:
            d_name = dim.get("name") or "未命名維度"
            warnings.append(
                f"自訂維度 `{d_name}` 自 `{eff}` 起生效且不回補歷史資料：圖表時間序列與說明須標示該生效切點。"
            )

    # Future SEO / GSC / GEO-AEO attribution extension slot (optional)
    attr = contract.get("attribution_schema")
    if isinstance(attr, dict) and attr:
        for slot_key in ("source_medium_field", "ai_referrer_patterns", "search_console_fields"):
            if attr.get(slot_key):
                extension_slots_ready.append(slot_key)

    passed = len(issues) == 0
    stats_line = (
        f"🧾 Format E 資料契約檢查（{contract.get('title', '未命名')} | {contract_mode}）："
        + ("全部防呆規則通過！" if passed else f"發現 {len(issues)} 項阻斷錯誤。")
        + (f"（另有 {len(warnings)} 項警示）" if warnings else "")
    )
    return {
        "passed": passed,
        "contract_mode": contract_mode,
        "data_availability": data_availability,
        "non_additive_metrics": sorted(non_additive_names),
        "issues": issues,
        "warnings": warnings,
        "extension_slots_ready": extension_slots_ready,
        "stats_line": stats_line,
    }


def _write_dual_js_json(payload: dict[str, Any], out_dir: Path, base_name: str, global_var: str) -> tuple[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{base_name}.json"
    js_path = out_dir / f"{base_name}.js"
    serialized = json.dumps(payload, ensure_ascii=False, indent=2)
    json_path.write_text(serialized, encoding="utf-8")
    js_path.write_text(f"window.{global_var} = {serialized};\n", encoding="utf-8")
    return str(json_path.resolve()), str(js_path.resolve())


def generate_constrained_demo_data(
    contract: dict[str, Any],
    out_dir: str,
    prefix: str = "demo",
    seed: int = 42,
    days: int = 30,
) -> dict[str, Any]:
    """Generate deterministic schema-faithful synthetic demo JSON + JS with mandatory watermark."""
    audit = audit_data_contract(contract)
    if not audit["passed"]:
        raise ValueError("資料契約未通過檢查，中止示範資料生成：" + "；".join(audit["issues"]))

    rng = random.Random(seed)
    mode = audit["contract_mode"]
    dims = contract.get("dimensions") or []

    # Determine earliest cutoff date if any non-retroactive dimension exists
    cutoff_dates: dict[str, date] = {}
    for d in dims:
        if isinstance(d, dict) and d.get("effective_from") and d.get("backfill") is False:
            with suppress(ValueError):
                cutoff_dates[str(d["name"])] = date.fromisoformat(str(d["effective_from"]))

    if cutoff_dates:
        earliest_cutoff = min(cutoff_dates.values())
        start_day = earliest_cutoff - timedelta(days=min(10, max(3, days // 3)))
    else:
        start_day = date.today() - timedelta(days=days - 1)

    rows: list[dict[str, Any]] = []
    invariants_verified: list[str] = []

    if mode == "event_tracking":
        # Extract sample values from dimensions when supplied
        dim_values: dict[str, list[str]] = {}
        for d in dims:
            if isinstance(d, dict) and d.get("name"):
                vals = d.get("values") or d.get("examples") or []
                if vals:
                    dim_values[str(d["name"])] = [str(v) for v in vals]

        pages = dim_values.get("page_name") or ["首頁", "學程", "學老誌"]
        click_locs = dim_values.get("click_location") or ["magazine_promotion", "program_card", "program_assistant_section"]
        has_funnel = bool(contract.get("funnels"))

        for offset in range(days):
            cur_date = start_day + timedelta(days=offset)
            cur_str = cur_date.isoformat()

            def _dim_val(name: str, val: str) -> str:
                cd = cutoff_dates.get(name)
                if cd and cur_date < cd:
                    return "(not set)"
                return val

            # page_view
            for pg in pages:
                users = rng.randint(18, 95)
                events = users + rng.randint(4, 60)
                rows.append({
                    "date": cur_str,
                    "event_name": "page_view",
                    "page_name": _dim_val("page_name", pg),
                    "click_location": "",
                    "install_platform": "",
                    "install_method": "",
                    "install_outcome": "",
                    "totalUsers": users,
                    "eventCount": events,
                })

            # click events (line_group_click, ai_assistant_click)
            for ev_name, loc in (("line_group_click", click_locs[0]), ("ai_assistant_click", click_locs[-1])):
                users = rng.randint(2, 18)
                events = users + rng.randint(0, 6)
                rows.append({
                    "date": cur_str,
                    "event_name": ev_name,
                    "page_name": "",
                    "click_location": _dim_val("click_location", loc),
                    "install_platform": "",
                    "install_method": "",
                    "install_outcome": "",
                    "totalUsers": users,
                    "eventCount": events,
                })

            # monotonic asymmetric install funnel
            if has_funnel:
                # 1) ios + manual_instructions -> app_installed strictly 0
                ios_click_u = rng.randint(1, 10)
                ios_click_e = ios_click_u + rng.randint(0, 2)
                rows.append({
                    "date": cur_str,
                    "event_name": "app_install_click",
                    "page_name": _dim_val("page_name", pages[0]),
                    "click_location": "",
                    "install_platform": _dim_val("install_platform", "ios"),
                    "install_method": _dim_val("install_method", "manual_instructions"),
                    "install_outcome": "",
                    "totalUsers": ios_click_u,
                    "eventCount": ios_click_e,
                })
                rows.append({
                    "date": cur_str,
                    "event_name": "app_installed",
                    "page_name": "",
                    "click_location": "",
                    "install_platform": _dim_val("install_platform", "ios"),
                    "install_method": _dim_val("install_method", "manual_instructions"),
                    "install_outcome": "",
                    "totalUsers": 0,
                    "eventCount": 0,
                })

                # 2) other + native_prompt -> strictly monotonic funnel
                click_u = rng.randint(5, 22)
                click_e = click_u + rng.randint(0, 4)
                res_u = rng.randint(0, click_u)
                res_e = max(res_u, min(click_e, res_u + rng.randint(0, 2)))
                acc_u = rng.randint(0, res_u)
                acc_e = max(acc_u, min(res_e, acc_u + rng.randint(0, 1)))
                inst_u = rng.randint(0, acc_u)
                inst_e = max(inst_u, min(acc_e, inst_u + rng.randint(0, 1)))

                rows.append({
                    "date": cur_str,
                    "event_name": "app_install_click",
                    "page_name": _dim_val("page_name", pages[0]),
                    "click_location": "",
                    "install_platform": _dim_val("install_platform", "other"),
                    "install_method": _dim_val("install_method", "native_prompt"),
                    "install_outcome": "",
                    "totalUsers": click_u,
                    "eventCount": click_e,
                })
                rows.append({
                    "date": cur_str,
                    "event_name": "app_install_result",
                    "page_name": _dim_val("page_name", pages[0]),
                    "click_location": "",
                    "install_platform": _dim_val("install_platform", "other"),
                    "install_method": _dim_val("install_method", "native_prompt"),
                    "install_outcome": _dim_val("install_outcome", "accepted"),
                    "totalUsers": acc_u,
                    "eventCount": acc_e,
                })
                if res_u > acc_u:
                    rows.append({
                        "date": cur_str,
                        "event_name": "app_install_result",
                        "page_name": _dim_val("page_name", pages[0]),
                        "click_location": "",
                        "install_platform": _dim_val("install_platform", "other"),
                        "install_method": _dim_val("install_method", "native_prompt"),
                        "install_outcome": _dim_val("install_outcome", "dismissed"),
                        "totalUsers": res_u - acc_u,
                        "eventCount": max(res_u - acc_u, res_e - acc_e),
                    })
                rows.append({
                    "date": cur_str,
                    "event_name": "app_installed",
                    "page_name": "",
                    "click_location": "",
                    "install_platform": _dim_val("install_platform", "other"),
                    "install_method": _dim_val("install_method", "native_prompt"),
                    "install_outcome": "",
                    "totalUsers": inst_u,
                    "eventCount": inst_e,
                })

        # Verify invariants
        assert all(r["totalUsers"] <= r["eventCount"] for r in rows), "totalUsers must be <= eventCount"
        invariants_verified.append("totalUsers <= eventCount")
        if has_funnel:
            invariants_verified.append("other_native_prompt: app_installed <= accepted <= result <= click")
            invariants_verified.append("ios_manual_instructions: app_installed == 0")
        if cutoff_dates:
            invariants_verified.append("pre_effective_from_custom_dimensions == '(not set)'")
    else:
        cats = (dims[0].get("values") if dims and isinstance(dims[0], dict) else None) or ["類別A", "類別B", "類別C", "類別D"]
        dim_key = (dims[0].get("name") if dims and isinstance(dims[0], dict) else None) or "category"
        metrics = contract.get("metrics") or [{"name": "value", "min": 10, "max": 100}]
        for offset in range(min(days, 12)):
            cur_date = start_day + timedelta(days=offset)
            for c in cats:
                rec: dict[str, Any] = {"date": cur_date.isoformat(), dim_key: c}
                for m in metrics:
                    if not isinstance(m, dict):
                        continue
                    lo = float(m.get("min", 10))
                    hi = float(m.get("max", 100))
                    rec[str(m["name"])] = round(rng.uniform(lo, hi), 2)
                rows.append(rec)
        invariants_verified.append("tabular_ranges_respected")

    payload = {
        "is_synthetic_demo": True,
        "watermark_banner": DEMO_WATERMARK,
        "contract_title": contract.get("title", "未命名"),
        "contract_mode": mode,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "seed": seed,
        "row_count": len(rows),
        "invariants_verified": invariants_verified,
        "rows": rows,
    }
    json_path, js_path = _write_dual_js_json(payload, Path(out_dir), f"{prefix}_demo_data", "DASHBOARD_DEMO_DATA")
    return {
        "ok": True,
        "is_synthetic_demo": True,
        "json_path": json_path,
        "js_path": js_path,
        "row_count": len(rows),
        "invariants_verified": invariants_verified,
    }


def swap_real_data(
    csv_path: str,
    contract: dict[str, Any],
    out_dir: str,
    dataset_key: str,
) -> dict[str, Any]:
    """Validate a real CSV against contract required columns and emit dual JS/JSON marked non-synthetic."""
    headers, records, encoding = _read_csv_safe(csv_path)
    required = [str(c) for c in (contract.get("required_columns") or [])]
    missing = [c for c in required if c not in headers]
    if missing:
        raise ValueError(f"真實 CSV 缺少資料契約必填欄位：{', '.join(missing)}")

    na_tokens = {"", "NA", "N/A", "-", "—", "...", "*", "＊", "null", "None"}
    na_counts = {h: sum(1 for r in records if r.get(h, "") in na_tokens) for h in headers}

    payload = {
        "is_synthetic_demo": False,
        "contract_title": contract.get("title", dataset_key),
        "source_csv": Path(csv_path).name,
        "encoding_detected": encoding,
        "swapped_at": datetime.now().isoformat(timespec="seconds"),
        "row_count": len(records),
        "columns": headers,
        "na_counts": na_counts,
        "rows": records,
    }
    json_path, js_path = _write_dual_js_json(payload, Path(out_dir), f"{dataset_key}_data", "DASHBOARD_DATA")
    return {
        "ok": True,
        "is_synthetic_demo": False,
        "json_path": json_path,
        "js_path": js_path,
        "row_count": len(records),
        "encoding": encoding,
        "na_counts": na_counts,
    }


def build_google_sheets_config(
    spreadsheet_id: str,
    tabs: list[str],
    ga4_measurement_id: str = "",
    out_js_path: str | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate live Google Sheets config.js with ZERO embedded stale fallback data."""
    sid = (spreadsheet_id or "").strip()
    if not sid or not re.fullmatch(r"[A-Za-z0-9_-]+", sid):
        raise ValueError(f"無效的 Google Spreadsheet ID：{spreadsheet_id}")
    ga_id = (ga4_measurement_id or "").strip()
    if ga_id and not re.fullmatch(r"G-[A-Z0-9]+", ga_id, re.IGNORECASE):
        raise ValueError(f"無效的 GA4 Measurement ID：{ga_id}（應為 G- 開頭字串或留空）")

    sheet_urls = {
        t: f"https://docs.google.com/spreadsheets/d/{sid}/gviz/tq?tqx=out:csv&sheet={quote(t)}"
        for t in tabs
    }
    cfg: dict[str, Any] = {
        "SPREADSHEET_ID": sid,
        "SPREADSHEET_VIEW_URL": f"https://docs.google.com/spreadsheets/d/{sid}/edit?usp=sharing",
        "SHEET_CSV_URLS": sheet_urls,
        "GA4_MEASUREMENT_ID": ga_id,
        "ALLOW_BROKEN_TEST_PARAM": True,
        "FETCH_TIMEOUT_MS": 12000,
    }
    if extra:
        cfg.update(extra)

    if out_js_path:
        p = Path(out_js_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        js_text = (
            "/**\n"
            " * 自動產生之 Google Sheets 活連線設定檔（零本機舊備胎！）\n"
            " */\n"
            f"window.DASHBOARD_CONFIG = {json.dumps(cfg, ensure_ascii=False, indent=2)};\n"
        )
        p.write_text(js_text, encoding="utf-8")
        cfg["out_js_path"] = str(p.resolve())
    return cfg


def export_looker_studio_blueprint(
    matrix_spec: dict[str, Any],
    out_md_path: str | None = None,
) -> dict[str, Any]:
    """Classify Interaction Matrix controls into Page-Level vs. Group-Level Looker Studio filters."""
    title = matrix_spec.get("title") or "Looker Studio 報表建置藍圖"
    data_source = matrix_spec.get("data_source") or "Google Sheets / GA4"
    controls = list(matrix_spec.get("controls") or [])
    components = list(matrix_spec.get("components") or [])
    precomputed = list(matrix_spec.get("precomputed_columns") or [])
    optional_metrics = list(matrix_spec.get("optional_metrics") or [])

    page_level: list[dict[str, Any]] = []
    group_level: list[dict[str, Any]] = []
    metric_toggles: list[str] = []

    for ctrl in controls:
        filtered_ids = []
        highlighted_ids = []
        unchanged_ids = []
        for comp in components:
            cid = str(comp.get("id"))
            rx = str((comp.get("reactions") or {}).get(ctrl, "Unchanged")).strip().lower()
            if rx in ("filter", "重算", "篩選"):
                filtered_ids.append(cid)
            elif rx in ("highlight", "標亮"):
                highlighted_ids.append(cid)
            else:
                unchanged_ids.append(cid)

        total = max(1, len(components))
        if len(filtered_ids) == 0:
            continue
        if len(filtered_ids) == total:
            page_level.append({"control": ctrl, "applies_to": filtered_ids})
        elif len(filtered_ids) == 1 and ctrl in optional_metrics:
            metric_toggles.append(f"`{ctrl}` → 綁定 `{filtered_ids[0]}` 圖表之「選用指標（Optional Metrics）」")
        else:
            group_level.append({
                "control": ctrl,
                "group_ids": filtered_ids,
                "unchanged_ids": unchanged_ids,
                "note_highlight_limit": highlighted_ids,
            })

    lines = [
        f"# {title} — Looker Studio (Data Studio) 實作對照表",
        "",
        f"- **資料來源**：{data_source}",
        "",
        "## 一、 建議預先於 Google Sheets 算好的固定欄位",
    ]
    if precomputed:
        for col in precomputed:
            lines.append(f"- `{col}`")
    else:
        lines.append("- （本專案暫無額外需預先計算之固定欄位）")

    lines.extend(["", "## 二、 頁面層級篩選器（Page-Level — 影響全部元件）"])
    if page_level:
        for pl in page_level:
            lines.append(f"- **`{pl['control']}`** → 套用至全部元件：{', '.join(f'`{i}`' for i in pl['applies_to'])}")
    else:
        lines.append("- （無全域 Filter 控制項）")

    lines.extend(["", "## 三、 群組層級篩選器（Group-Level — 只框選指定元件組成群組）"])
    if group_level:
        for gl in group_level:
            extra_hl = (
                f"；原設計標亮（`{', '.join(gl['note_highlight_limit'])}`）於 Looker Studio 可搭配交叉篩選或維持常駐顯示"
                if gl["note_highlight_limit"]
                else ""
            )
            lines.append(
                f"- **`{gl['control']}`** → 僅將 `{', '.join(gl['group_ids'])}` 設為群組並綁定篩選器；"
                f"`{', '.join(gl['unchanged_ids']) or '無'}` 保持群組外不動{extra_hl}。"
            )
    else:
        lines.append("- （無群組篩選需求）")

    lines.extend(["", "## 四、 選用指標（Optional Metrics）"])
    if metric_toggles:
        for mt in metric_toggles:
            lines.append(f"- {mt}")
    elif optional_metrics:
        for om in optional_metrics:
            lines.append(f"- 開啟圖表右上角「選用指標」：加入 `{om}`")
    else:
        lines.append("- （無）")

    md = "\n".join(lines) + "\n"
    written = None
    if out_md_path:
        p = Path(out_md_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(md, encoding="utf-8")
        written = str(p.resolve())

    return {
        "ok": True,
        "page_level_controls": page_level,
        "group_level_controls": group_level,
        "optional_metrics": optional_metrics,
        "output_path": written,
        "markdown": md,
    }


if __name__ == "__main__":
    with suppress(AttributeError, OSError, ValueError):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Format E Dashboard Black-Box Engine")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_audit = sub.add_parser("audit-contract", help="Audit a tabular or event_tracking data contract JSON.")
    p_audit.add_argument("--contract", required=True, help="Path to contract JSON file.")

    p_demo = sub.add_parser("gen-demo", help="Generate constrained watermarked synthetic demo JSON/JS.")
    p_demo.add_argument("--contract", required=True, help="Path to contract JSON file.")
    p_demo.add_argument("--out-dir", required=True, help="Output directory.")
    p_demo.add_argument("--prefix", default="demo", help="Output filename prefix.")
    p_demo.add_argument("--seed", type=int, default=42)
    p_demo.add_argument("--days", type=int, default=30)

    p_swap = sub.add_parser("swap-real", help="Validate real CSV against contract and emit dual JS/JSON.")
    p_swap.add_argument("--csv", required=True)
    p_swap.add_argument("--contract", required=True)
    p_swap.add_argument("--out-dir", required=True)
    p_swap.add_argument("--key", required=True)

    p_cfg = sub.add_parser("build-sheets-config", help="Generate honest live Google Sheets config.js.")
    p_cfg.add_argument("--spreadsheet-id", required=True)
    p_cfg.add_argument("--tabs", required=True, help="Comma-separated sheet tab names.")
    p_cfg.add_argument("--ga4-id", default="")
    p_cfg.add_argument("--out-js", default=None)

    p_lk = sub.add_parser("export-looker", help="Export Looker Studio Page vs. Group filter blueprint.")
    p_lk.add_argument("--matrix", required=True, help="Path to matrix spec JSON.")
    p_lk.add_argument("--out-md", default=None)

    args = parser.parse_args()
    if args.cmd == "audit-contract":
        contract = json.loads(Path(args.contract).read_text(encoding="utf-8"))
        res = audit_data_contract(contract)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        sys.exit(0 if res["passed"] else 1)
    elif args.cmd == "gen-demo":
        contract = json.loads(Path(args.contract).read_text(encoding="utf-8"))
        res = generate_constrained_demo_data(contract, args.out_dir, prefix=args.prefix, seed=args.seed, days=args.days)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif args.cmd == "swap-real":
        contract = json.loads(Path(args.contract).read_text(encoding="utf-8"))
        res = swap_real_data(args.csv, contract, args.out_dir, args.key)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif args.cmd == "build-sheets-config":
        tabs = [t.strip() for t in args.tabs.split(",") if t.strip()]
        res = build_google_sheets_config(args.spreadsheet_id, tabs, ga4_measurement_id=args.ga4_id, out_js_path=args.out_js)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif args.cmd == "export-looker":
        ms = json.loads(Path(args.matrix).read_text(encoding="utf-8"))
        res = export_looker_studio_blueprint(ms, out_md_path=args.out_md)
        out = {k: v for k, v in res.items() if k != "markdown"}
        print(json.dumps(out, ensure_ascii=False, indent=2))
