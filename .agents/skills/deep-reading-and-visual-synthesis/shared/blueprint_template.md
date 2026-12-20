# `02_phase2_generation_blueprint.md` 樹狀主幹＋分枝範本

> **職責**：標準結構（`## 0` ＋ 選定 `## Format X 分枝藍圖`）。
> - **骨架先建與硬閘門**：進 Phase 2 **即建骨架**（狀態 `主幹待拍板`），未拍板主幹填 **`[待使用者明示拍板]`**，選定分枝填 **`[待確認分枝細節]`**（禁談完補寫；智慧直通僅限格式）。中文菜單拍板（禁默許；單一維度 `auto_apply_default: true` 僅免該項）➔ 覆寫改 `主幹確認`；`01_plan.md` 確認 ➔ 改 `分枝規劃完成`。**尚存任何佔位符禁進 `02_build*` 或派 Subagent！** 交付勾 `- [x]`；全確認改 `已交付`。
> - **Subagent 切片**：僅傳 `## 0` ＋該分枝（開溯源附 `00_sources_and_citations.md`）；不回寫 `01`，不在 `01`/Medium 附本檔連結。

```markdown
# 【第二階段生成藍圖】<專案主題>
- **日期**：YYYY-MM-DD | **Phase 1**：`./01_phase1_socratic_log.md`（Fast-Track：`./00_source_article.md`） | **狀態**：主幹待拍板 / 主幹確認 / 分枝規劃完成 / 執行中 / 已交付

## 0. 主幹全域錨點（派發所有 Subagent 必傳）
- **素材**：<體裁>（`data/*.csv` ＋ `*_說明書.md`）｜**嚴格溯源**：<未開 / 範圍 A/B/C，`00_sources_and_citations.md`，對內|對外>
- **選定格式分枝**：[待使用者明示拍板] `[ ] D` / `[ ] A` / `[ ] B` / `[ ] C` / `[ ] E`
- **範圍取捨**：<理由與邊界；無損擴展 vs. 單故事>
- **全域三支柱（中文菜單明示拍板，禁默許；分枝可覆寫）**：
  - **設計光譜**：[待使用者明示拍板]（`純淨標準版` / `重點標註版` / `主題創意版`）
  - **預設筆風**：[待使用者明示拍板]（`<style_id>.md`）
  - **分層配色**：[待使用者明示拍板]（圖表＋文件佈景）
  - **定裝理由**：[待使用者明示拍板]
- **控制與覆寫**：Subagent/單執行緒｜`sequential_confirm` (`D➔A➔B➔C➔E`)｜Git：`<偏好>`｜覆寫：`<無/詳述>`

---
<!-- 僅留選定之 Format 節；未完成 01_plan.md 確認前須留 [待確認分枝細節] -->

## Format D 分枝藍圖（量化統計圖表）
- **分枝狀態與覆寫**：[待確認分枝細節]（承襲主幹 或 覆寫光譜／筆風／色票）
- **D 內部節奏**：`batch_generation` / `step_by_step_tutor`（僅作用 D）
- **口徑消歧**：`df_detail` 真實 `Min/Max`、`df_other` 選項 1/2、合法 `NA`、多表鍵值
- **圖表選型**：<逐圖 `檔名 -> 圖型`、捨棄理由、需否 `*_slide.png`>｜**家族規格**：<選定 `families/family*.md`>
- **交付（`./02_outputs/`＋`02_color_registry.json`）**：`- [ ] <01_chart_xxx.png> — <定位>`

## Format A 分枝藍圖（視覺化知識圖譜）
- **分枝狀態與覆寫**：[待確認分枝細節]（承襲主幹 或 覆寫）
- **分圖與 T1～T5**：<`01/02/03+`、分支、拓撲與取捨>
- **交付（`./02_outputs/`）**：`- [ ] <01_article_master_structure_map.png> — <定位>`

## Format B 分枝藍圖（深度報告 ／ Medium）
- **分枝狀態與覆寫**：[待確認分枝細節]（承襲主幹 或 覆寫）
- **載體與精度**：A4 PDF（`modern_sans` / `clreq_kaiti`）或 Medium｜字數：`<需求>`｜精度：`直覺約數` / `精確實數`（`--exact-numbers`）
- **文體混搭**：<逐章 `genres/*.md`、配圖或 `7.44"` A4 簡圖切點>
- **交付（`./02_outputs/`）**：`- [ ] <02_report.md/.pdf 或 02_medium_article.md> — <定位>`

## Format C 分枝藍圖（16:9 視距自適應簡報）
- **分枝狀態與覆寫**：[待確認分枝細節]（承襲主幹 或 覆寫）
- **定位與視距**：北極星 AST、情境、$D/H$、`min_font_pt >= 12.0pt`、顆粒度
- **章節清單**：<逐頁議題與 D `*_slide.png`；鎖入 `02c_slide_spec_lock.json`>
- **主題創意版 DNA**：`L1`/`L2`/`L3`、母題、動態色票、`20/80` 配額｜**品管**：`option_c_2x2_and_high_risk`
- **交付（`./02_outputs/`＋`02c_slide_spec_lock.json`）**：`- [ ] <03_slides.pptx> — <定位>`

## Format E 分枝藍圖（數據儀表板 — 摘要）
- **10 節規格書**：[`./02e_dashboard_spec.md`](./02e_dashboard_spec.md)（過 `--verify-dashboard-spec`）
- **定位與覆寫**：[待確認分枝細節]（A/B/C｜受眾｜雙裝置 `1280+390` 或僅桌機｜光譜／筆風／色票）
- **載體與連線**：網頁(`02_build_web.md`)/Looker(`02_build_bi_studio.md`)｜`google_sheets_live`(零舊備胎)/`offline_bundled`｜GA4：`<無/G-...>`
- **部署紀錄**：`provider`｜倉庫／站點｜網址｜Sheets 連結｜日期
- **交付（`./02_outputs/<dir>/`）**：`- [ ] index.html＋test-desktop.json（雙裝置含 test-mobile.json）`
```
