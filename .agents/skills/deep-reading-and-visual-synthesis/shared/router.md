# 階段二主幹總路由與分枝隔離調度中心（Phase 2 Trunk Router）

> **職責**：Phase 2 樹狀主幹入口：① 立即建 `02_phase2_generation_blueprint.md` 骨架（[`blueprint_template.md`](./blueprint_template.md)）；② 拍板格式（`A/B/C/D/E`）與全域三支柱（[`style_and_color_core.md`](./style_and_color_core.md)）完稿 `## 0`；③ 僅開選定 `01_plan.md`；④ 佔位符清零後採 **Subagent 隔離**或**單執行緒接力**建構驗收（未選 **0 讀取**）。

```text
Phase 1 / Fast-Track (00_source + 01_log + data/*.csv)
  └─▶ [主幹] 建藍圖骨架 ➔ 格式 ＋ 三支柱明示拍板 (style_and_color_core.md) ➔ ## 0
        ├─▶ D: format_d_charts/  (01_plan ➔ 02_build_core + families/ ➔ 03_qa)
        ├─▶ A: format_a_diagram/ (01_plan ➔ 02_build ➔ 03_qa)
        ├─▶ B: format_b_document/(01_plan ➔ genres/* + 02_build_pdf|medium ➔ 03_qa)
        ├─▶ C: format_c_slides/  (01_plan ➔ 02_build [Step 3/4A] ➔ 03_qa)
        └─▶ E: format_e_dashboard/(01_plan ➔ 02_build ➔ 03_qa)
```

> [!CAUTION]
> **防跳步硬閘門（骨架先建 × 智慧直通邊界 × 三支柱明示拍板）**：
> 1. **骨架先建、逐步覆寫**：進 Phase 2（含 Fast-Track）**立即建 `02_phase2_generation_blueprint.md` 骨架**，未拍板項填 **`[待使用者明示拍板]`**（主幹）或 **`[待確認分枝細節]`**（分枝），禁談完才一次補寫。
> 2. **「智慧直通」僅限格式選擇，絕不跳過三支柱**：明講格式（如「畫圖＋寫 Medium」鎖 `D+B`）僅免問格式並鎖入 `## 0`，**仍須完整列出三支柱所有選項**（模式 1/2/3、當前身分全部筆風、配色）待明示挑選（唯當次明指或對應單一維度 `"auto_apply_default": true` 僅免問該項，其餘未開啟維度仍留 `[待使用者明示拍板]`）。**禁將「無異議／僅改大綱」視為默許預設！**
> 3. **佔位符開工硬閘門**：進 `02_build*.md`、派 Subagent 或生成產出前必查藍圖；**尚存 `[待使用者明示拍板]` 或 `[待確認分枝細節]` 絕對禁止開工**！

---

## 一、 主幹步驟 1：格式選擇與「自給自足邊界鐵律」

| 體裁與場景 | 核心特徵 | 建議格式分枝（A/B/C/D/E） |
| :--- | :--- | :--- |
| **A. 實證研究與數據集** | 樣本 $N$、分布、跨期／跨區／多類 | **D＋B＋C**（選配 **E**／**A**） |
| **B. 策略與商業管理** | 管理模型、轉型、因果對比或治理 | **A＋B＋C** |
| **C. 系統與工程方法** | 技術堆疊、管線、資料流或防禦 | **A＋B＋C** |
| **D. 跨領域評論長文** | 多學科視角、理論演化與思維重構 | **A＋B** |
| **E. Medium 每週一圖** | CSV＋說明書，單故事（去冗餘） | **僅 D（1～2 單面板圖）＋ B（Medium，免 PDF）** |
| **F. 分配與密度導學** | CSV＋說明書，學 10 大分配圖 | **僅 D（`step_by_step_tutor` 1 圖＋五步解說）** |

> [!IMPORTANT]
> **【自給自足邊界鐵律】**：
> 1. **無統計圖不選 D**；**僅需在 PDF／PPT 內插簡單流程概念圖時絕不為此選 A 或 D**：
>    - **B 自給自足**：[`../formats/format_b_document/02_build_pdf.md`](../formats/format_b_document/02_build_pdf.md) 呼叫 `generate_mindmap.py` A4 直向簡圖 API（`setup_a4_portrait_canvas`、`draw_a4_node_box`、`draw_a4_arrow`、`save_a4_portrait_figure`，`7.44"`/`189mm`, `300 DPI`）；禁塞高密度 Format A 進 A4。
>    - **C 自給自足**：[`../formats/format_c_slides/02_build.md`](../formats/format_c_slides/02_build.md) 用原生向量（`F3-A`/`F3-B`/`F4-A`）或模式 3 `Tier 3` `render_svg_to_png_300dpi` HTML+SVG 透明底層。
> 2. **僅需獨立全景知識圖譜 `.png`（`23.8"×12.6"–15.4"`, T1～T5）才選 A**；**B＋C 雙軌分工**（細節留 B、高視距口報歸 C）。
> 3. **A2 無損擴展 vs. Medium**：一般文獻分支 $>4$ 以拆圖（`01/02/03+`）、擴章、加頁展開；Medium 限單故事（1～2 獨立單面板圖＋原生 Markdown，字數依需求＋去冗餘，禁 `ncols=2` 與 PDF）。

---

## 二、 主幹步驟 2：全域三支柱明示拍板 ＋ 分枝計畫（`01_plan.md`）

1. **全域預設（完整列舉＋明示拍板）**：依 [`blueprint_template.md`](./blueprint_template.md) 建藍圖骨架後，開 [`style_and_color_core.md`](./style_and_color_core.md) **完整列出**模式 1/2/3、當前身分全部筆風與配色選項，獲**明示拍板**（禁推定默許）再覆寫 `## 0` 所有 `[待使用者明示拍板]`。
2. **分枝計畫（未選 0 讀取，可局部覆寫模式／筆風／配色）**：
   - D ➔ [`../formats/format_d_charts/01_plan.md`](../formats/format_d_charts/01_plan.md) ｜ A ➔ [`../formats/format_a_diagram/01_plan.md`](../formats/format_a_diagram/01_plan.md) ｜ B ➔ [`../formats/format_b_document/01_plan.md`](../formats/format_b_document/01_plan.md)
   - C ➔ [`../formats/format_c_slides/01_plan.md`](../formats/format_c_slides/01_plan.md) ｜ E ➔ [`../formats/format_e_dashboard/01_plan.md`](../formats/format_e_dashboard/01_plan.md)
3. **覆寫分枝與開工前清零**：各分枝獲明示確認後覆寫 `[待確認分枝細節]`（不回寫 `01_phase1_socratic_log.md`，不在 `01` 或 Medium 繳交區附 `02` 連結）；**動工前必驗藍圖零佔位符**！

---

## 三、 分枝執行與驗收（Subagent 隔離優先 ＋ 單執行緒備援）

> **佇列與作用域**：預設 **`D ➔ A ➔ B ➔ C ➔ E`**（含 D 必先完成以供圖檔與 `02_color_registry.json`）。`batch_generation`／`step_by_step_tutor` **僅作用於 D 內部**，不覆蓋跨格式 `sequential_confirm`。

### 模式 A：分格式 Subagent 隔離（優先）
- **主對話負責**：主幹與 `01_plan.md` 確認、藍圖佔位符清零與維護、交付確認，及互動關卡（C `Step 3`/`Step 4A`、D `step_by_step_tutor`、E 雲端部署確認）。
- **Subagent 隔離封包（最小必要集）**：僅傳單格式 `02_build*.md`＋`03_qa.md` 與：
  1. `00_source_article.md`（需資料含 `data/<原檔名>.csv`）與 `01_phase1_socratic_log.md`
  2. 共享狀態：`02_color_registry.json`（存在或 D/E）；選 C 必傳 `02c_slide_spec_lock.json`；B/C 嵌 D 圖附 `02_outputs/*.png`（含 `*_slide.png`）清單
  3. 藍圖之 **`## 0. 主幹全域錨點` ＋ 該格式 `## Format X 分枝藍圖`**（不傳他枝）
  4. 該格式 `02_build*.md`＋`03_qa.md`（B 併傳選定之 `genres/*.md`；D 併傳選定 1～2 個 `families/*.md`；E 併傳 `formats/format_d_charts/02_build_core.md` 與選定 `families/*.md`）
  5. [`visual_cognition_core.md`](./visual_cognition_core.md) ＋ 該格式單一筆風檔 ＋（模式 2/3）[`editorial_narrative_spec.md`](./editorial_narrative_spec.md) 或 [`creative_armory/INDEX.md`](./creative_armory/INDEX.md)
- Subagent 完跑 `03_qa.md`（含 `--cleanup`）回報後，主對話確認並勾藍圖 `- [x]` 再啟下枝（除非核准無依賴並行）。

### 模式 B：單執行緒備援（無 Subagent 環境）
- 嚴守 `sequential_confirm` 按 **`D ➔ A ➔ B ➔ C ➔ E`** 每輪僅載當前格式 `02_build*.md`＋`03_qa.md`（加共通底盤、單一筆風、按需模式 2/3），黑盒呼叫 `scripts/` 生成並驗收 ➔ **⏸️ 獲確認**再進下枝。

### 統一結案與 Git 同步
- 全選定格式確認後，藍圖改 **`已交付`**，按需開 [`../setup/git_sync_and_evolution_protocol.md`](../setup/git_sync_and_evolution_protocol.md) 執行雙倉庫同步、E 部署、Medium 繳交或 Step E1～E3。
