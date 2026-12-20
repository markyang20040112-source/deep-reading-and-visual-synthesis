# 公私雙倉庫 Git 同步、Format E 雲端部署與技能優化靈感進化協定（Git Sync, Web Deployment & Evolution Protocol）

> **單一職責定位（Single Responsibility）**：本檔由 [`../SKILL.md`](../SKILL.md) 按需拆出，專責處理 **① 作者公私雙倉庫自動同步與跨電腦一鍵還原**、**② Format E 數據儀表板雲端直推部署（Netlify / Cloudflare Pages 擇一，GitHub Pages subtree 備援）**、**③ Medium 每週一圖單檔連結推送與課堂繳交區塊**，以及 **④ 技能優化靈感之 Step E1～E3 查證、GitHub Issues 三通道自動回報與暫存檔歸零閉環**。**日常閱讀與畫圖階段不開啟本檔，唯有準備執行 Git 同步／網站發布／Step E1～E3 技能進化時才按需讀取**！

---

> **轉換 4 結案進度路標（Closure Signpost）**：當所有選定格式交付並驗收完畢進入本檔時，先向使用者輸出 3 行進度路標：
> `✅ 已完成交付：<列出本次已交付並驗收之格式與主要檔案>`
> `📍 目前階段：結案同步、雲端部署與技能進化（Step E1～E3）`
> `👉 下一步建議：確認是否執行 ① Git 雙倉同步／Format E 部署；② 結算 reading_sessions/_pending_skill_inspirations.md 暫存靈感`

## 一、 公私雙倉庫架構與跨電腦無損同步指令（Owner Dual-Repo Sync）

1. **雙倉庫徹底隔離架構**：
   - **外層公開倉庫（Public）**：`https://github.com/markyang20040112-source/deep-reading-and-visual-synthesis.git`。透過根目錄 `.gitignore` 嚴格排除 `reading_sessions/`、`config/owner_styles/` 與 `config/user_preferences.json`，僅包含核心技能規範、渲染引擎與空白範本。
   - **內層私人資產倉庫（Private）**：`reading_sessions/` 內綁定 `https://github.com/markyang20040112-source/deep-reading-and-visual-synthesis-Private-.git`，同步所有 `reading_sessions/` 專案與 `reading_sessions/_owner_private_config/`（`user_preferences.json` 與 `owner_styles/*.md`）。
2. **一鍵還原與雙向同步 CLI 指令**：
   - **另一台電腦一鍵還原私人設定與紀錄**：
     ```bash
     python .agents/skills/deep-reading-and-visual-synthesis/scripts/hcl_color_engine.py --restore-private
     ```
   - **階段完成／隨時跨裝置檢查點同步（Checkpoint Sync）**：
     當 `git_sync_mode == "auto_push_main"` 且完成第二階段產出，或作者要求「先同步到 Git／我要換裝置」時，先將最新進度寫入 `01_phase1_socratic_log.md`（Phase 1）或 `02_phase2_generation_blueprint.md`（Phase 2），再執行：
     ```bash
     python .agents/skills/deep-reading-and-visual-synthesis/scripts/hcl_color_engine.py --sync-private -m "wip(session): checkpoint sync for device handoff"
     ```
     *(註：唯有改動 `.agents/skills/` 核心技能檔（Step E3）時，才於工作區根目錄同步推送公開倉庫；外部使用者若設 `git_sync_mode == "none"` 則僅存本機。)*

---

## 二、 Format E（數據儀表板）雲端直推部署規範

每當生成 Format E 互動式數據儀表板時，依 **[`../formats/format_e_dashboard/02_build_web.md`](../formats/format_e_dashboard/02_build_web.md)**（或 Looker Studio 版 **[`../formats/format_e_dashboard/02_build_bi_studio.md`](../formats/format_e_dashboard/02_build_bi_studio.md)**）執行：
1. 確保已封裝完整 Deploy-Ready 靜態結構（純 `./` 相對路徑、`css/style.css`、`js/gephi_palette.js`、`js/config.js`、`js/analytics.js`、`js/dashboard.js`、`.nojekyll`、`.gitignore`、`README.md`；`offline_bundled` 含 `data/*_data.js` & `.json`，`google_sheets_live` 嚴禁打包舊備胎）。
2. 驗收完畢後，依 `web_deploy.provider`（`github_pages` / `netlify` / `cloudflare_pages` / `looker_studio` / `ask_every_time` / `none`）**擇一平台**執行部署並回報正式網址，細節見 `formats/format_e_dashboard/02_build_web.md` 第六節。
3. **【嚴禁內層 `git init` 鐵律】**：嚴禁於儀表板目錄內執行 `git init`；發布至 GitHub Pages 時一律透過外部暫存資料夾推送獨立公開倉庫或使用 `git subtree split`，徹底避免嵌套 `.git` 子模組衝突。

---

## 三、 Medium 每週一圖專欄之 GitHub 單一檔案推送與課堂繳交區塊

執行 **[`../formats/format_b_document/02_build_medium.md`](../formats/format_b_document/02_build_medium.md)** 工作流時：
1. 將 Phase 1 完整討論與收斂軌跡自 Stage 0 起以「先建骨架（未及小節標 `（待討論）`）＋ 每輪增量覆寫」方式詳實寫入 `reading_sessions/<YYYYMMDD_主題簡稱>/01_phase1_socratic_log.md`；Phase 2 樹狀主幹與分枝決策則依時機 A「先建骨架（含 `[待使用者明示拍板]`／`[待確認分枝細節]` 硬閘門）＋ 逐步覆寫」記錄於同目錄 `02_phase2_generation_blueprint.md`（無需於 `01_phase1_socratic_log.md` 或下方課堂繳交區塊額外附掛 `02` 連結）。
2. 依使用者倉庫設定同步（注意：作者私人倉庫預設不對外公開；若課堂繳交需公開檢視連結，請另以 Secret Gist 或獨立公開倉庫頁分享該單一檔案）。
3. 在回覆結尾輸出符合課堂 Google Doc（[每週一圖：作業範例](https://docs.google.com/document/d/1ZQUB9kwHqW162xjAFyPbVNEs-kJQteMvxohhGVhCad0/edit?usp=sharing)）格式的一鍵複製繳交區塊：
   ```text
   {學號} {姓名}
   {您的 medium.com 報導連結}
   {您在 Gemini 網頁版製作資料說明書的分享連結 (AI 對話 1)}
   https://github.com/markyang20040112-source/deep-reading-and-visual-synthesis/blob/main/reading_sessions/<YYYYMMDD_主題簡稱>/01_phase1_socratic_log.md
   ```

---

## 四、 技能優化靈感之「紀錄、運用、GitHub Issues 回報與刪除」三步閉環（Step E1 ～ Step E3）

1. **觸發與暫存規則**：對話進行中察覺可優化處時，僅寫入 `reading_sessions/_pending_skill_inspirations.md`（格式：`[編號] | [來源] | [類別] | [目標檔案] | [觀察痛點與具體改良構想]`）並附註一句提示，**嚴禁中途離題或私自改檔**。
2. **最終成果驗收後之三步進化閉環（Step E1 ～ Step E3）**：
   - **Step E1（提議本機升級 ＋ 一鍵回報原作者 GitHub Issues）**：
     列出暫存靈感，詢問使用者：(1) 是否同意檢索文獻評估升級本機技能庫？(2) 是否呼叫 [`../scripts/report_skill_feedback.py`](../scripts/report_skill_feedback.py) 以固定代號格式（`[FR-FLOW]` / `[FR-VIS]` / `[FR-STYLE]` / `[FR-CODE]` / `[FR-DOC]` / `[FR-BUG]`）回報至原作者公開倉庫（**`https://github.com/markyang20040112-source/deep-reading-and-visual-synthesis/issues`**）？（支援通道 A `gh issue create`、通道 B Google Apps Script Webhook、通道 C 預填網址）。
     - **【呼叫前友善詢問三項選填資訊（不強迫填寫）】**：在正式執行 `report_skill_feedback.py` 前，AI 必須先以友善、零壓力的方式詢問使用者是否願意一併提供以下 **3 項選填資訊**（若使用者選擇略過，直接不帶對應參數送出，內文將自動標示為 `未提供`）：
       1. **作品展示或魔改連結（`--showcase-url`）**：成果網站、報告／圖表連結或自訂魔改技能倉庫網址。
       2. **聯絡方式（`--contact`）**：如 GitHub ID（`@username`）或 Email，方便原作者日後回頭聯繫或請教細節。
       3. **後續分享與交流意願（`--open-to-share`）**：`yes`（願意分享優化後技能檔、筆風或作品）／`ask`（請先聯繫確認後再分享）／`no`（暫不方便提供檔案或聯繫）。
     - **標準 CLI 呼叫範例**（選填參數可依使用者回覆自由省略）：
       ```bash
       python .agents/skills/deep-reading-and-visual-synthesis/scripts/report_skill_feedback.py reading_sessions/_pending_skill_inspirations.md --category FR-VIS --summary "精煉一句話摘要" --files "formats/format_d_charts/02_build_core.md" --showcase-url "https://example.com/showcase" --contact "@github-id" --open-to-share yes
       ```
   - **Step E2（查證文獻與修改方案確認）**：檢索實證研究或工程標準，回報「(1) 實證依據、(2) 預計修改檔案與具體條文」待使用者拍板。
   - **Step E3（無損寫入 ＋ 跨檔連動同步 ＋ 模式 3 成功創意案例回饋入庫閉環）**：將理論補入 [`../THEORY_ARCHIVE.md`](../THEORY_ARCHIVE.md)，將精煉規則寫入對應單一職責檔。
     - **【格式 D ⇄ 格式 E ⇄ 分配圖形 ⇄ 規劃大腦強制連動條款】**：若更新涉及圖表配色、編碼鐵律或選型邏輯，必須同步更新 `formats/format_d_charts/02_build_core.md`、`formats/format_e_dashboard/02_build_web.md`、`formats/format_d_charts/01_plan.md`、對應之 `formats/format_d_charts/families/family*.md`、`scripts/hcl_color_engine.py` 與 `scripts/gephi_palette.js`；若涉及個人設定或筆風檔異動，須同步維持 `.agents/skills/deep-reading-and-visual-synthesis/config/` 與 `reading_sessions/_owner_private_config/` 位元組一致，並確保 `tests/run_all.py` 全數通過！
     - **【主題創意版（原模式 3）成功創意案例回饋入庫閉環（Creative Armory Case Feedback-to-Library Loop）】**：當某次 **主題創意版（原模式 3 `bespoke_metaphor`）** 專案原創出全新的具象材質、純幾何物理結構（Form-as-Metaphor）或空間隱喻視覺方案，並經使用者實戰驗收勝出後，於 Step E3 依下列兩步沉澱入庫：
       1. **建立單一原子案例卡**：將去專案化之適用時機、防誤導邊界、核心 API／原生實作骨架寫成 1 份獨立 `.md` 檔案，放入 [`../shared/creative_armory/cases/`](../shared/creative_armory/cases/) 下對應之視覺編碼分類目錄（`01_texture_and_container/`、`02_structural_geometry/` 或 `03_spatial_and_thematic/`）。
       2. **僅追加 1 行單行索引**：於 [`../shared/creative_armory/INDEX.md`](../shared/creative_armory/INDEX.md) 索引表追加**恰好 1 行摘要與連結**，嚴禁將長篇實作細節複製進 `INDEX.md`、`SKILL.md` 或 `shared/style_and_color_core.md`，確保案例庫隨實戰持續擴充時仍維持 $O(1)$ 注意力與極低 Token 負擔。
3. **🗑️ 暫存檔清理與歸零刪除時機**：於 Step E1/E2 遭使用者否決或於 Step E3 寫入完成後，**當下立即從 `reading_sessions/_pending_skill_inspirations.md` 移除該筆已完成／已否決之靈感**；若清單中僅剩 `[LOCKED / DEFERRED]` 封存靈感則保留檔案供日後解鎖，若已無任何剩餘條目則**當下立即刪除 `reading_sessions/_pending_skill_inspirations.md`** 確保暫存區歸零！
