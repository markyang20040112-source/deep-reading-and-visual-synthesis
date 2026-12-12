# 階段二主幹總路由與分枝隔離調度中心（Phase 2 Trunk Router）

> **職責**：Phase 2 樹狀主幹入口：① 立即建 `02_phase2_generation_blueprint.md` 骨架（[`blueprint_template.md`](./blueprint_template.md)）；② 以固定中文菜單拍板格式（`A/B/C/D/E`）與全域三支柱（[`style_and_color_core.md`](./style_and_color_core.md)）完稿 `## 0`；③ 僅開選定 `01_plan.md`；④ 佔位符清零後採 **Subagent 隔離**或**單執行緒接力**建構驗收（未選 **0 讀取**）。

```text
Phase 1 / Fast-Track (00_source + 01_log + data/*.csv + [選配] 00_sources_and_citations)
  └─▶ [主幹] 建藍圖骨架 ➔ 中文菜單拍板格式 ＋ 三支柱 (style_and_color_core.md) ➔ ## 0 ➔ [轉換 2 路標]
        ├─▶ D: format_d_charts/  (01_plan ➔ 02_build_core + families/ ➔ 03_qa)
        ├─▶ A: format_a_diagram/ (01_plan ➔ 02_build ➔ 03_qa)
        ├─▶ B: format_b_document/(01_plan ➔ genres/* + 02_build_pdf|medium ➔ 03_qa)
        ├─▶ C: format_c_slides/  (01_plan ➔ 02_build [Step 3/4A] ➔ 03_qa)
        └─▶ E: format_e_dashboard/(01_plan ➔ 02_build ➔ 03_qa)
```

> [!CAUTION]
> **防跳步硬閘門（骨架先建 × 智慧直通邊界 × 三支柱明示拍板）**：
> 1. **骨架先建、逐步覆寫**：進 Phase 2（含 Fast-Track）**立即建 `02_phase2_generation_blueprint.md` 骨架**，未拍板項填 **`[待使用者明示拍板]`**（主幹）或 **`[待確認分枝細節]`**（分枝），禁談完才一次補寫。
> 2. **「智慧直通」僅限格式選擇，絕不跳過三支柱**：明講格式（如「畫圖＋寫 Medium」鎖 `D+B`）僅免問格式並鎖入 `## 0`，**仍須以中文三元組菜單完整列出三支柱所有選項**（視覺風格光譜、當前身分全部筆風、分層配色）待明示挑選（唯當次明指或對應單一維度 `"auto_apply_default": true` 僅免問該項，其餘未開啟維度仍留 `[待使用者明示拍板]`）。**禁將「無異議／僅改大綱」視為默許預設！**
> 3. **佔位符開工硬閘門**：進 `02_build*.md`、派 Subagent 或生成產出前必查藍圖；**尚存 `[待使用者明示拍板]` 或 `[待確認分枝細節]` 絕對禁止開工**！

---

## 一、 主幹步驟 1：五大格式中文菜單與「自給自足邊界鐵律」

| 格式分枝（中文名稱） | 一句話白話定義 | 對產出的具體影響（未選 0 讀取） |
| :--- | :--- | :--- |
| **A｜知識圖譜** | 高解析全景邏輯與結構圖 `.png` | 5 大瑞士網格拓撲＋防撞排版，分支過多自動無損拆圖（`01/02/03+`）。 |
| **B｜深度報告／專欄** | 印刷級 A4 `.pdf` 或 Medium 原生 `.md` | 支援四文體混搭、可選正文數字精度（直覺約數 vs. 精確實數）；PDF 內建 A4 簡圖免選 A。 |
| **C｜視距自適應簡報** | `16:9` 高可讀口報 `.pptx` | DISCAS `min_font_pt >= 12.0pt`、13 種無框版型、Step 3/4A 雙停頓與三階品管。 |
| **D｜量化統計圖表** | 5 大家族 30+ 出版級統計圖 `.png` | 純明細精確統計、跨圖鎖色（`02_color_registry.json`），選配 `*_slide.png` 供簡報用。 |
| **E｜互動數據儀表板** | 零後端單頁互動網頁（可離線或部署） | 嚴格同色連動 D、3 種動態版型，支援本機雙擊與一鍵上線。 |

- **場景建議**：實證／數據集 **D＋B＋C**（選配 **E/A**）；策略／工程 **A＋B＋C**；長文 **A＋B**；Medium 專欄 **D（1～2 單面板圖）＋ B（Medium）**；10 大分配導學 **僅 D（逐張導學）**。
- **自給自足邊界**：無統計圖不選 D；報告／簡報插簡單流程圖不選 A 或 D——**B** 於 [`02_build_pdf.md`](../formats/format_b_document/02_build_pdf.md) 呼 `generate_mindmap.py` 之 `setup_a4_portrait_canvas`（`7.44"`, `300 DPI`）；**C** 於 [`02_build.md`](../formats/format_c_slides/02_build.md) 用原生向量或主題創意版 `L3` `render_svg_to_png_300dpi`。僅需獨立全景圖譜才選 A；A2 擴展採拆圖／擴章／加頁，Medium 禁 `ncols=2` 與 PDF。

---

## 二、 主幹步驟 2：全域三支柱中文菜單拍板 ＋ 轉換 2 路標 ➔ 分枝 `01_plan.md`

1. **全域預設（菜單驅動＋明示拍板）**：依 [`blueprint_template.md`](./blueprint_template.md) 建藍圖後，開 [`style_and_color_core.md`](./style_and_color_core.md) 並呼叫 `format_user_preference_menus()` **完整列出**三支柱中文三元組菜單，獲**明示拍板**再覆寫 `## 0` 所有 `[待使用者明示拍板]`（同步鎖定嚴格溯源開關狀態）。
2. **轉換 2 路標（主幹 ➔ 分枝規劃）**：主幹拍板完畢後輸出 3 行路標（`✅ 主幹格式與三支柱已鎖定` ➔ `📍 進入各格式細部規劃 01_plan.md` ➔ `👉 依序確認選定分枝細節清零佔位符`），隨即**僅開啟選定之 `01_plan.md`**（未選 0 讀取）：
   - D ➔ [`../formats/format_d_charts/01_plan.md`](../formats/format_d_charts/01_plan.md) ｜ A ➔ [`../formats/format_a_diagram/01_plan.md`](../formats/format_a_diagram/01_plan.md) ｜ B ➔ [`../formats/format_b_document/01_plan.md`](../formats/format_b_document/01_plan.md)
   - C ➔ [`../formats/format_c_slides/01_plan.md`](../formats/format_c_slides/01_plan.md) ｜ E ➔ [`../formats/format_e_dashboard/01_plan.md`](../formats/format_e_dashboard/01_plan.md)
3. **開工前清零**：各分枝確認後覆寫 `[待確認分枝細節]`（不回寫 `01` 紀錄、不在 `01` 或 Medium 繳交區附 `02` 連結）；**動工前必驗藍圖零佔位符**！

---

## 三、 分枝執行、轉換 3/4 路標與驗收（Subagent 隔離優先 ＋ 單執行緒備援）

> **佇列與作用域**：預設 **`D ➔ A ➔ B ➔ C ➔ E`**（含 D 必先完成以供圖檔與 `02_color_registry.json`）。`batch_generation`／`step_by_step_tutor` **僅作用於 D 內部**，不覆蓋跨格式 `sequential_confirm`。

### 執行軌道 A：分格式 Subagent 隔離（優先）
- **主對話負責**：主幹與 `01_plan.md` 確認、藍圖維護、交付確認，與互動關卡（C `Step 3`/`Step 4A`、D 逐張導學、E 部署確認）。
- **Subagent 隔離封包（最小必要集）**：僅傳單格式 `02_build*.md`＋`03_qa.md` 與：
  1. `00_source_article.md`（需資料含 `data/<原檔名>.csv`）、`01_phase1_socratic_log.md`；**若開啟嚴格溯源，必附 `00_sources_and_citations.md`**
  2. 共享狀態：`02_color_registry.json`（存在或 D/E）；選 C 必傳 `02c_slide_spec_lock.json`；B/C 嵌 D 圖附 `02_outputs/*.png`（含 `*_slide.png`）清單
  3. 藍圖之 **`## 0. 主幹全域錨點` ＋ 該格式 `## Format X 分枝藍圖`**（不傳他枝）
  4. 該格式 `02_build*.md`＋`03_qa.md`（B 併傳選定 `genres/*.md`；D 併傳選定 1～2 個 `families/*.md`；E 併傳 `formats/format_d_charts/02_build_core.md` 與選定 `families/*.md`）
  5. [`visual_cognition_core.md`](./visual_cognition_core.md) ＋ 該格式單一筆風檔 ＋（選用專版時）[`editorial_narrative_spec.md`](./editorial_narrative_spec.md) 或 [`creative_armory/INDEX.md`](./creative_armory/INDEX.md)
- **轉換 3 路標（單格式交付 ➔ 下一格式）**：Subagent 完跑 `03_qa.md`（含 `--cleanup`）回報並獲確認勾 `- [x]` 後，向使用者輸出 3 行路標提示剛交付之格式與下一格式，詢問是否推進（除非核准無依賴並行）。

### 執行軌道 B：單執行緒備援（無 Subagent 環境）
- 嚴守 `sequential_confirm` 按 **`D ➔ A ➔ B ➔ C ➔ E`** 每輪僅載當前格式規格並黑盒呼叫 `scripts/` 生成驗收 ➔ **⏸️ 獲確認並輸出轉換 3 路標**再進下枝。

### 轉換 4 路標（全格式交付 ➔ 結案同步與靈感進化）
- 全選定格式確認後藍圖改 **`已交付`**，輸出 3 行結案路標（提示可選：Git 雙倉同步 / 網站部署 / Step E1～E3 暫存靈感評估），按需開 [`../setup/git_sync_and_evolution_protocol.md`](../setup/git_sync_and_evolution_protocol.md)。
