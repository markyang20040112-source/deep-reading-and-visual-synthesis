# `02_phase2_generation_blueprint.md` 樹狀主幹＋分枝範本

> **單一職責**：`02_phase2_generation_blueprint.md` 標準結構（`## 0. 主幹全域錨點` ＋ 選定之 `## Format X 分枝藍圖`）。
> - **時機 A（骨架先建 ＋ 佔位符硬閘門 ＋ 漸進覆寫）**：
>   1. **進 Phase 2 立即建骨架**（狀態 `主幹待拍板`）：未拍板主幹／三支柱填 **`[待使用者明示拍板]`**；若格式已鎖定則同步建選定分枝並填 **`[待確認分枝細節]`**（格式未定前先建 `## 0`，鎖定後補建選定分枝；禁談完才補寫，智慧直通僅限格式、絕不跳過三支柱）。
>   2. **逐輪覆寫**：格式與三支柱獲明示拍板（禁推定默許；僅單一維度設 `"auto_apply_default": true` 者免問該項）➔ 覆寫 `[待使用者明示拍板]` 改 `主幹確認`；分枝 `01_plan.md` 確認 ➔ 覆寫 `[待確認分枝細節]` 改 `分枝規劃完成`（未選整節省略）。
>   3. **開工硬閘門**：**尚存任何 `[待使用者明示拍板]` 或 `[待確認分枝細節]` 時，絕對禁止進 `02_build*`、派 Subagent 或生成任何產出！** 交付確認 ➔ 勾 `- [x]`；全確認 ➔ 改 `已交付`。
> - **Subagent 切片與獨立性**：清零後僅傳 `## 0` ＋ 該格式分枝；不貼 Phase 1 長文、不回寫 `01_phase1_socratic_log.md`、不在 `01` 或 Medium 繳交區附本檔連結。

```markdown
# 【第二階段生成藍圖與決策紀錄】<專案主題>
- **建立時間**：YYYY-MM-DD | **Phase 1 依據**：`./01_phase1_socratic_log.md`（Fast-Track 填 `./00_source_article.md`） | **狀態**：主幹待拍板 / 主幹確認 / 分枝規劃完成 / 執行中 / 已交付

## 0. 主幹全域錨點（Trunk Global Anchor — 派發所有 Subagent 必傳）
- **任務體裁與路由**：<實證/策略/架構/評論/Medium每週一圖/10大分配導學>（分步 / 格式智慧直通 / Fast-Track）
- **選定格式分枝**：[待使用者明示拍板]（格式智慧直通時直接鎖定勾選）`[ ] D` / `[ ] A` / `[ ] B` / `[ ] C` / `[ ] E`
- **範圍取捨與排除理由**：<選定理由與自給自足邊界；A2 無損擴展 vs. Medium>
- **全域預設三支柱（完整列選項待明示拍板，禁推定默許；各分枝可局部覆寫）**：
  - **設計光譜**：[待使用者明示拍板]（模式 1 `standard_rigorous` / 模式 2 `editorial_narrative` / 模式 3 `bespoke_metaphor`）
  - **預設筆風（`Slot 1～8`）**：[待使用者明示拍板]（當前身分全部可用 `<style_id>.md` 中擇一）
  - **分層配色**：[待使用者明示拍板]（`chart_palette`：鎖定色票 vs. `derive_thematic_palette` ＋ `document_theme`）
  - **定裝理由**：[待使用者明示拍板]
- **執行控制**：Subagent 隔離 / 單執行緒備援｜佇列 `sequential_confirm` (`D➔A➔B➔C➔E`)｜Git 同步：`<偏好>`
- **全域客製覆寫**：內容／敘事：`<無或詳述>`｜視覺／排版：`<依標準或詳述>`

---
<!-- 以下僅保留本次勾選之 Format 分枝節（格式未定前先省略，鎖定後補建）；未完成 01_plan.md 明示確認前須留 [待確認分枝細節] -->

## Format D 分枝藍圖（量化統計圖表）
- **分枝狀態與覆寫**：[待確認分枝細節]（承襲主幹 或 指定模式／筆風／色票）
- **D 內部節奏**：`batch_generation` / `step_by_step_tutor`（僅作用於 D 內部）
- **資料口徑與消歧**：`df_detail` 真實 `Min/Max`、`df_other` 選項 1/2、合法 `NA` 與血統提醒
- **圖表選型與取捨**：<逐圖 `檔名 -> 圖型`、選型與捨棄理由、需否 `*_slide.png` 供 C>
- **按需家族規格**：<僅列選定 `formats/format_d_charts/families/family*.md`>
- **交付（`./02_outputs/` ＋ `02_color_registry.json`）**：`- [ ] <01_chart_xxx.png> — <定位>`

## Format A 分枝藍圖（視覺化知識圖譜）
- **分枝狀態與覆寫**：[待確認分枝細節]（承襲主幹 或 指定模式／筆風／主題）
- **分圖與 T1～T5 拓撲**：<分圖數 `01/02/03+`、各圖分支、首選拓撲與取捨>
- **交付（`./02_outputs/`）**：`- [ ] <01_article_master_structure_map.png> — <定位>`

## Format B 分枝藍圖（深度報告 ／ Medium 專欄）
- **分枝狀態與覆寫**：[待確認分枝細節]（承襲主幹 或 指定模式／筆風／主題）
- **體裁與路徑**：文體 1～4（A4 PDF ➔ `02_build_pdf.md`） / 文體 5（Medium `<=1,600` 字 ➔ `02_build_medium.md`）
- **PDF 字體（文體 1～4）**：`modern_sans` / `clreq_kaiti`（標楷體＋首行空兩格）
- **大綱與配圖分工**：<章節／七步大綱、內建 `7.44"` A4 簡圖切點或 D 配圖位置>
- **交付（`./02_outputs/`）**：`- [ ] <02_report.md / .pdf 或 02_medium_article.md> — <定位>`

## Format C 分枝藍圖（16:9 視距自適應簡報）
- **分枝狀態與覆寫**：[待確認分枝細節]（承襲主幹 或 指定模式／筆風／主題）
- **Step 1 定位與視距地板**：北極星 AST、情境、$D/H$ 與 DISCAS `min_font_pt >= 12.0pt`、顆粒度
- **單一議題章節清單**：<逐頁議題與 D `*_slide.png` 連動；不早鎖版型，待 Step 3/4A 鎖入 `02c_slide_spec_lock.json`>
- **模式 3 DNA（僅模式 3）**：`Tier 1/2/3`、核心母題、動態色票（`light_classroom`/`dark_stage`）、`20/80` 配額
- **品管偏好**：`option_c_2x2_and_high_risk`
- **交付（`./02_outputs/` ＋ `02c_slide_spec_lock.json`）**：`- [ ] <03_slides.pptx> — <定位>`

## Format E 分枝藍圖（數據儀表板）
- **分枝狀態與覆寫**：[待確認分枝細節]（承襲主幹 或 指定模式／筆風／色票）
- **呈現架構與圖表**：模式 A 工作台 / B Bento / C Web+全景圖；內部圖表、`df_other` 消歧、模式 2/3 組件
- **雲端部署紀錄（部署後補齊）**：`provider`｜站點／專案名｜正式網址｜部署日期
- **交付（`./02_outputs/<dashboard_dir>/`）**：`- [ ] index.html（Deploy-Ready）＋（選配）靜態全景圖 .png`
```
