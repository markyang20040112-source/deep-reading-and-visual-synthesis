---
name: deep-reading-and-visual-synthesis
description: >-
  Theory-grounded 5-step Socratic reading and 3-loop Data Codebook storytelling/10-distribution-chart tutor (Phase 1),
  followed by a tree-structured Phase 2 workflow: thin trunk (format selection, self-sufficient embedded-diagram boundaries, hybrid global style/color defaults, trunk+branch blueprint) branching into 5 independent format folders (A diagrams, B PDF/Medium, C DISCAS slides, D 5-family 30+ charts, E zero-backend dashboards), each running `01_plan -> 02_build -> 03_qa` with per-format Subagent isolation or sequential fallback, plus empirical skill evolution & GitHub Issues feedback.
  Activate when a user uploads or discusses an article, business case, research paper, report, dataset + Data Codebook (資料說明書), or video transcript for deep reading, critical analysis, statistical distribution tutoring, data journalism, or visual synthesis.
---

# 深度閱讀引導與視覺化知識統整 — 樹狀總控台 (Master Router)

> [!IMPORTANT]
> **【第零關：雙倉隔離、身分驗證、外部初始化與 30 天更新】**
> 採 **Public（規範／引擎／範本）＋ Private（私人資產與 `reading_sessions/`，`.gitignore` 隔離）** 雙倉。啟動檢核 `config/user_preferences.json`（範本 [`user_preferences.template.json`](./config/user_preferences.template.json)，呼 `hcl_color_engine.check_user_identity_and_load_prefs()`）：
> 1. **作者（`markyang20040112-source`）**：自動從 Private 還原設定與 `config/owner_styles/`，`"onboarding_completed"` 鎖 `true`，**日常禁讀 [`onboarding_wizard.md`](./setup/onboarding_wizard.md)**！
> 2. **外部新用戶**：無設定時**強制開 [`onboarding_wizard.md`](./setup/onboarding_wizard.md)** 建色票、中文菜單摘要與 `config/user_styles/` 筆風。
> 3. **30 天無損更新**：依 `update_check.interval_days: 30` 呼 `check_skill_updates.py`，保護 `config/` 與 `reading_sessions/*`。

> [!IMPORTANT]
> **五大核心運作鐵律（Core Operational Laws）**：
> 1. **階段一前期對齊 ＋ 按需外掛**：開 [`phase1_socratic_reading_guide.md`](./phase1_reading/phase1_socratic_reading_guide.md) 跑 Stage 0 與 **Gate 1 進門對齊（動態定流＋外掛開關）**，再僅開單一協定（[`mode1`](./phase1_reading/mode1_article_socratic_protocol.md) / [`mode2`](./phase1_reading/mode2_dataset_codebook_protocol.md)）與已選 `modules/*.md`（未選 **0 讀取**）；建 `01_phase1_socratic_log.md` 骨架（未討論標 `（待討論）`）每輪覆寫，禁預讀 `shared/`、`formats/`（唯軌道 C 連動 [`family4`](./formats/format_d_charts/families/family4_distribution_and_density.md)）。
> 2. **階段二樹狀分枝 ＋ 路標 ＋ 硬閘門**：進 Phase 2（Fast-Track 先存 `00` 與唯讀 `data/*.csv`）開 **[`shared/router.md`](./shared/router.md)**，依 4 大轉場路標推進，**先建 `02_phase2_generation_blueprint.md` 骨架**（標 `[待使用者明示拍板]`／`[待確認分枝細節]`）➔ 拍板格式與三支柱（[`style_and_color_core.md`](./shared/style_and_color_core.md)）➔ 僅開選定 `formats/format_*/01_plan.md`；**殘留佔位符嚴禁開工或派 Subagent**！清零後採 **Subagent 隔離**（開溯源必附 `00_sources_and_citations.md`）或 **`D➔A➔B➔C➔E` 逐項確認**（未選 **0 讀取**）。
> 3. **菜單與食譜分離 ＋ 中文三元組穿透**：面向使用者固定列「**中文名稱｜一句話定義｜對產出影響**」菜單（光譜：`純淨標準版`/`重點標註版`/`主題創意版` × `format_user_preference_menus()` 全筆風 × 分層配色；**智慧直通僅限格式、禁推定默許**），分枝 `01_plan.md` 可局部覆寫。
> 4. **黑盒引擎鐵律**：`scripts/*.py` 與 `.js` API 載於各規格檔，**直接 `import` 呼叫，嚴禁讀 `scripts/` 原始碼（除錯除外）**！
> 5. **靈感生命週期**：僅暫存 `reading_sessions/_pending_skill_inspirations.md`，**嚴禁中斷或私改**；驗畢按需開 [`git_sync_and_evolution_protocol.md`](./setup/git_sync_and_evolution_protocol.md) 跑 Step E1～E3。

---

## 一、 樹狀檔案地圖（Tree File Map）

| 模組路徑 | 唯一職責 | 開啟時機 |
| :--- | :--- | :--- |
| **[`SKILL.md`](./SKILL.md)** | 總控台：Gate 0、五大鐵律、樹狀地圖與歸檔規則。 | 啟動預設載入。 |
| `config/` ([範本](./config/user_preferences.template.json) · [筆風契約](./config/styles/_style_schema_template.md)) | 個人化範本（含中文菜單欄位）與 8 插槽筆風契約（私人資產隔離於 `owner_styles/`、`user_styles/`）。 | 驗身與定裝讀單一筆風檔。 |
| `setup/` ([初始化](./setup/onboarding_wizard.md) · [同步進化](./setup/git_sync_and_evolution_protocol.md)) | 外部初始化；雙倉庫同步、Format E 部署、Medium 繳交與 Step E1～E3。 | 外部首次／結案進化按需。 |
| `phase1_reading/` ([總路由](./phase1_reading/phase1_socratic_reading_guide.md) · [文獻](./phase1_reading/mode1_article_socratic_protocol.md) · [數據](./phase1_reading/mode2_dataset_codebook_protocol.md) · [溯源](./phase1_reading/modules/citation_vault_protocol.md) · [蒐集](./phase1_reading/modules/auto_research_protocol.md) · [說明書](./phase1_reading/modules/codebook_prep_protocol.md)) | **Phase 1**：Stage 0、前期對齊、動態思辨或三迴路；`modules/` 預設 **0 讀取**。 | 先總路由，按需單開。 |
| `shared/` (**[router](./shared/router.md)** · [blueprint](./shared/blueprint_template.md) · [style](./shared/style_and_color_core.md) · [cognition](./shared/visual_cognition_core.md) · [重點標註](./shared/editorial_narrative_spec.md) · [創意庫](./shared/creative_armory/INDEX.md)) | **Phase 2 主幹**：格式與邊界、藍圖、菜單配色、認知底盤、海報標註／創意庫。 | 進 Phase 2 開 `router.md`；選用才讀專檔。 |
| `formats/` (**[A](./formats/format_a_diagram/01_plan.md)** · **[B](./formats/format_b_document/01_plan.md)** · **[C](./formats/format_c_slides/01_plan.md)** · **[D](./formats/format_d_charts/01_plan.md)** · **[E](./formats/format_e_dashboard/01_plan.md)**) | **五大獨立分枝**：各含 `01_plan ➔ 02_build* ➔ 03_qa`。 | **僅開選定分枝**（未選 0 讀取）。 |
| [`scripts/`](./scripts/hcl_color_engine.py) | **黑盒引擎**：`ingest_source_material`、`hcl_color_engine`、`gephi_palette.js`、`generate_mindmap`、`pdf_report_engine`、`pptx_slide_engine`、`verify_visual_outputs`、`report_skill_feedback`、`check_skill_updates`。 | 擷取、體檢、繪圖、驗收直接呼叫。 |
| **[`THEORY_ARCHIVE.md`](./THEORY_ARCHIVE.md)** | 實證科學理論封存庫（T01～T26）。 | 查理論出處或 Step E3。 |

---

## 二、 專案歸檔與結案規則（`reading_sessions/`）

1. **嚴禁存入 `.agents/skills/`**，統一歸於 `reading_sessions/<YYYYMMDD_主題簡稱>/`：
   - `data/<原檔名>.csv`（唯讀）；多 CSV 嚴守 **1 CSV : 1 說明書**（`data/<名>_說明書.md`）並於 `00_source_article.md` 建總索引。
   - `00_source_article.md`（或 `00_drive_source_files/`）：素材或說明書存檔；開嚴格溯源另建 `00_sources_and_citations.md`（`[S#]` 帳本，預設僅對內核實）。
   - `01_phase1_socratic_log.md`：Phase 1 紀錄（先建骨架、未討論標 `（待討論）` 逐輪覆寫；不附 `02` 連結）。
   - `02_phase2_generation_blueprint.md`：藍圖（進 Phase 2 建骨架；殘留 `[待使用者明示拍板]`／`[待確認分枝細節]` 禁開工）；選 C 存 `02c_slide_spec_lock.json`，選 D/E 存 `02_color_registry.json`。
   - `02_outputs/`：僅存正式交付與腳本；驗畢立刻執行 `verify_visual_outputs.py --cleanup`。
   - `reading_sessions/_pending_skill_inspirations.md`：`[編號] | [來源] | [類別] | [目標檔案] | [痛點與改良]`。
2. **雙倉庫同步、網站發布與 Step E1～E3**：全格式確認後輸出結案路標，按需開 [`setup/git_sync_and_evolution_protocol.md`](./setup/git_sync_and_evolution_protocol.md)。
