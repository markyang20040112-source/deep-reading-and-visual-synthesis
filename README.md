**繁體中文** ｜ [English](./README.en.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg">
  <img alt="深度閱讀引導與視覺化知識統整 — Deep Reading & Visual Synthesis" src="./assets/banner-light.svg" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/pipeline-badges-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/pipeline-badges-light.svg">
  <img alt="執行順序：01 匯入素材 → 02 對話讀透 → 03 挑風格與版型 → 04 五大視覺產出 → 05 自動品管交付" src="./assets/pipeline-badges-light.svg" width="100%">
</picture>

[為什麼做這個技能](#why) · [五大產出格式](#formats) · [實戰成果畫廊](#showcase) · [快速上手](#quickstart) · [系統架構](#architecture) · [回饋與授權](#feedback)

---

<a id="why"></a>

## 💡 為什麼做這個技能？

平常把長文、論文、影片連結或數據表直接丟給一般 AI，最常遇到三個問題：**只拿到看完就忘的罐頭摘要**、**數據分析容易亂猜算錯或把合計列混進去**，以及**每次開新對話都要重講自己喜歡的配色、語氣與版面習慣**。

**「深度閱讀引導與視覺化知識統整」**就是為了把 AI 從「代寫摘要機器」升級成**陪伴思考的導讀夥伴 × 出版級製圖工作室**：

> [!TIP]
> **這個技能的三大特色**
> 1. **先讀透、再出圖（趕時間也能一鍵直通）**：會把網頁、YouTube 字幕、PDF、Word 或表格整理成乾淨底稿，透過分段提問陪你挖出關鍵洞見，也支援明確指令直接跳關生成成品。
> 2. **專屬配色與筆風，一次設定永久生效**：首次啟用會引導你建立專屬色票與寫作語氣；個人設定與歷史閱讀紀錄皆受 `.gitignore` 隔離保護，更新技能核心絕不覆蓋你的心血。
> 3. **做完自動檢查防撞與跑色，沒過關不交付**：所有圖表與排版皆由底層程式精準算座標並自動轉圖檢查，確認零壓字、零破版並清理暫存檔後才交到你手上。

---

<a id="formats"></a>

## 🎨 五大產出格式一次看懂

| 格式 | 成品形式 | 最適合的情境 | 核心亮點 |
| :--- | :--- | :--- | :--- |
| **A｜知識圖譜** | 高解析全景 `.png` 圖表 | 一眼看懂長文脈絡、商業邏輯或架構對比 | 自動計算卡片間距防撞，主題過大時無損拆圖 |
| **B｜報告與專欄** | 印刷級 A4 `.pdf` 或 `.md` 專欄 | 正式研究報告歸檔、讀書筆記或長文發表 | PDF 內建直向流程簡圖；專欄自動控管篇幅與排版 |
| **C｜高階簡報** | 16:9 `.pptx` 簡報檔 | 會議口頭報告、課堂發表、提案簡報 | 依投影視距調整大字級、多元版型與三階視覺品管 |
| **D｜統計與敘事圖** | 高解析統計圖 `.png`（30+ 圖型） | 數據分析、研究插圖、專題報導 | 標準版與創意隱喻雙軌呈現，跨多張圖自動鎖定同色 |
| **E｜互動儀表板** | 零後端單頁互動網頁 | 想讓讀者自行篩選條件、看明細的互動作品 | 本機雙擊即可離線開啟，也支援一鍵部署成線上網站 |

---

<a id="showcase"></a>

## 🖼️ 實戰成果畫廊

以下皆為使用公開研究文獻與政府公開統計資料產出的真實成品（本倉庫內的個人筆記與隱私紀錄已透過 `.gitignore` 嚴格隔離）：

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="./assets/showcase/01_knowledge_map_mckinsey.png">
        <img src="./assets/showcase/01_knowledge_map_mckinsey.png" alt="Format A 知識圖譜：McKinsey 百年轉型全景" width="100%">
      </a>
      <br />
      <strong>Format A｜知識圖譜（結構全景）</strong><br />
      將長篇商業研究文獻自動拆解為「問題痛點 ➔ 四大核心支柱 ➔ 落地實證」，卡片與箭頭自動避讓零重疊。
    </td>
    <td width="50%" valign="top">
      <a href="./assets/showcase/02_chart_scissors_standard.png">
        <img src="./assets/showcase/02_chart_scissors_standard.png" alt="Format D 標準統計圖：台灣觀光出入境剪刀差" width="100%">
      </a>
      <br />
      <strong>Format D｜標準編輯室敘事圖</strong><br />
      以乾淨折線搭配差距色帶與重點標註，直接點出多年期數據背後的關鍵落差。
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="./assets/showcase/03_chart_horizon_creative.png">
        <img src="./assets/showcase/03_chart_horizon_creative.png" alt="Format D 創意隱喻圖：國境海平面上下失衡鏡像" width="100%">
      </a>
      <br />
      <strong>Format D｜創意隱喻圖（同份數據不同表達）</strong><br />
      將同一組出入境數據化為「海平面上下鏡像」，透過基準虛線讓失衡幅度一目了然。
    </td>
    <td width="50%" valign="top">
      <a href="./assets/showcase/04_chart_momentum_arrows.png">
        <img src="./assets/showcase/04_chart_momentum_arrows.png" alt="Format D 向量動量圖：來臺景點名氣與真愛落差" width="100%">
      </a>
      <br />
      <strong>Format D｜雙向向量動量圖</strong><br />
      用空心起點與實心箭頭同時呈現兩項指標的「方向與落差」，右側自動對齊差值欄。
    </td>
  </tr>
</table>

---

<a id="quickstart"></a>

## 🚀 快速上手

只要把這個技能放進支援 Agent Skills 的環境，就能直接開始使用（**完全沒有 GitHub 或雲端帳號也能 100% 本機運作**）：

1. **取得本倉庫**：
   ```bash
   git clone https://github.com/markyang20040112-source/deep-reading-and-visual-synthesis.git
   ```
2. **安裝基礎繪圖套件**（建議使用 Python 3.10+）：
   ```bash
   pip install matplotlib numpy pandas
   ```
3. **丟入素材並啟動對話**：
   將文章網址、YouTube 連結、PDF／Word 檔或數據表格丟給你的 AI Agent；首次啟動會自動帶你完成 **1 分鐘個人化配色與語氣設定**，之後便會自動套用。

<details>
<summary>🔧 選配套件與 7 套安全網測試指令（輸出 PDF / PPTX / 擷取連結或開發者驗證用）</summary>

- **進階格式與自動擷取選配**（僅在需要對應功能時安裝）：
  ```bash
  pip install Pillow python-pptx playwright pymupdf pymupdf4llm python-docx requests youtube-transcript-api
  playwright install chromium
  ```
- **執行完整 7 套自動化回歸測試**：
  ```bash
  py .agents/skills/deep-reading-and-visual-synthesis/tests/run_all.py
  ```

</details>

---

<a id="architecture"></a>

## 🏗️ 系統架構總覽

![Deep Reading & Visual Synthesis 核心架構圖](./技能說明與架構圖/skill_architecture_overview.png)

> 📖 **想看更完整的功能介紹、設計哲學與每個模組的分工說明？**  
> 請閱讀 👉 **[技能介紹與架構指南（白話功能解說 ＋ 完整架構流程與模組職責）](./技能說明與架構圖/技能介紹與架構指南.md)**

```mermaid
flowchart LR
    S0["01 匯入素材<br/>網頁 / 影片 / PDF / 表格"] --> P1["02 對話讀透<br/>分段提問與數據驗算"]
    P1 --> Trunk["03 挑風格與版型<br/>主幹定裝與分枝規劃"]
    Trunk --> Formats["04 五大視覺產出<br/>A 圖譜 · B 報告 · C 簡報 · D 圖表 · E 網頁"]
    Formats --> QA["05 自動品管交付<br/>防撞檢查 · 鎖色驗證 · 清理暫存"]
```

---

## 🔍 進階結構與工程規範（開發者與維護者展開檢視）

<details>
<summary>📦 完整倉庫全景檔案地圖（點擊展開）</summary>

```text
deep-reading-and-visual-synthesis/
├── README.md                                                 # [繁中主門面] 產品介紹、成果畫廊、快速上手與架構導覽
├── README.en.md                                              # [英文門面] 英文精簡導覽版
├── LICENSE                                                   # MIT 授權條款（Copyright (c) 2026 Mark Yang）
├── .github/ISSUE_TEMPLATE/                                   # 問題回報與 6 大類別技能回饋表單
├── assets/                                                   # 統一視覺資產（雙模式橫幅、順序徽章條、成果展示圖、封面縮圖）
├── 技能說明與架構圖/                                           # [白話介紹與架構圖]
│   ├── skill_architecture_overview.png                       # 核心架構總覽圖
│   ├── 技能介紹與架構指南.md                                   # 完整功能介紹與模組職責說明
│   ├── generate_architecture_diagram.py                      # 架構圖生成腳本
│   └── architecture_diagram_spec.md                          # 架構圖規格與重繪提示詞
└── .agents/skills/deep-reading-and-visual-synthesis/         # 【核心技能定義區 — 採樹狀分枝與 O(1) 按需載入】
    ├── SKILL.md                                              # [總控台 <=8KB] Gate 0 身分驗證門神、五大運作鐵律、樹狀地圖與歸檔規範
    ├── THEORY_ARCHIVE.md                                     # [文獻庫] 實證認知心理與視覺排版文獻庫 (T01~T26)
    ├── config/                                               # [設定範本] 公開範本與 8 插槽筆風契約（私人資產受 .gitignore 隔離）
    │   ├── user_preferences.template.json
    │   ├── styles/_style_schema_template.md
    │   └── user_styles/.gitkeep
    ├── setup/                                                # [初始化與同步協定]
    │   ├── onboarding_wizard.md
    │   └── git_sync_and_evolution_protocol.md
    ├── phase1_reading/                                       # [階段一：深度閱讀與數據探索]
    │   ├── phase1_socratic_reading_guide.md
    │   ├── mode1_article_socratic_protocol.md
    │   └── mode2_dataset_codebook_protocol.md
    ├── shared/                                               # [階段二主幹與共用元件 — 極簡主幹，未選格式零讀取]
    │   ├── router.md
    │   ├── blueprint_template.md
    │   ├── style_and_color_core.md
    │   ├── visual_cognition_core.md
    │   ├── editorial_narrative_spec.md
    │   └── creative_armory/
    ├── formats/                                              # [階段二五大獨立格式分枝 — 01_plan ➔ 02_build* ➔ 03_qa]
    │   ├── format_a_diagram/
    │   ├── format_b_document/
    │   ├── format_c_slides/
    │   ├── format_d_charts/
    │   └── format_e_dashboard/
    ├── scripts/                                              # [底層黑盒擷取、色彩、繪圖、排版、驗收與回饋引擎]
    └── tests/                                                # [7 套自動化安全網回歸測試]
        └── run_all.py
```

</details>

<details>
<summary>⚙️ 核心執行階段與嚴格邊界（工程規範詳表 — 點擊展開）</summary>

| 執行階段 | 讀取檔案順序 | 核心職責（管什麼） | 嚴格邊界（不管什麼／禁止事項） |
| :--- | :--- | :--- | :--- |
| **0. Gate 0 啟動門神** | `SKILL.md` | 身分驗證與公私雙倉庫隔離（作者還原私人設定／新用戶導向 `onboarding_wizard.md`）、30 天更新節流與靈感暫存規則。 | 不存放具體提問話術或視覺排版參數；私人設定與 `reading_sessions/` 嚴格受 `.gitignore` 隔離。 |
| **1. 第一階段 (Phase 1)**<br>*(深度閱讀／數據探索)* | `phase1_socratic_reading_guide.md`<br>$\rightarrow$ `mode1_*` 或 `mode2_*` | 先執行 **Stage 0 垂直工序**（調用 `ingest_source_material.py` 自動將 URL / YouTube 字幕 / PDF / DOCX 轉為 `00_source_article.md`），再二擇一載入子協定執行 5 步蘇格拉底思辨或 CSV 三迴路分析；**首次互動前即建 `01_phase1_socratic_log.md` 骨架（未討論標 `（待討論）`）並逐輪增量覆寫**。 | **嚴禁提前讀取 `shared/` 或 `formats/` 任何檔案**（僅模式 2 軌道 C 按需連動 `family4`）；嚴禁等到 Phase 1 結束才一次補寫 `01`；嚴禁將大型 CSV 直接讀入 LLM 上下文消耗 Token。 |
| **2. 第二階段主幹 (Trunk)**<br>*(格式選擇＋全域三支柱)* | `shared/router.md`<br>+ `shared/style_and_color_core.md`<br>+ `shared/blueprint_template.md` | **一進 Phase 2 立即建 `02_phase2_generation_blueprint.md` 骨架**（未拍板項填 `[待使用者明示拍板]`／`[待確認分枝細節]`），拍板 Format A～E（落實自給自足邊界）並**完整列出三支柱所有可用選項**待明示拍板後覆寫 `## 0. 主幹全域錨點`。 | **「智慧直通」僅限格式選擇，絕不跳過三支柱**；嚴禁將「無異議／僅改大綱」視為默許預設；`01` 與 `02` 紀錄檔互不跨鏈附掛。 |
| **3. 分枝規劃 (Branch Plan)**<br>*(各格式內容細節決定)* | 僅開選定格式之<br>`formats/format_*/01_plan.md` | 確認 `## 0` 無 `[待使用者明示拍板]` 後，依選定分枝規劃拓撲、文體與 PDF 字體（B）、DISCAS 視距與模式 3 Tier/DNA（C）、30+ 圖表選型（D）、儀表板模式（E）及分枝局部覆寫，獲明示確認後覆寫藍圖對應之 `[待確認分枝細節]`。 | **未選中之格式分枝 100% 零讀取**；Format C 此階段嚴禁提前鎖死版型代號；**藍圖殘留任何佔位符前嚴禁開工或派 Subagent**。 |
| **4. 隔離建構與驗收**<br>*(Build & QA — Subagent 優先)* | 僅開當前格式之<br>`02_build*.md` + `03_qa.md`<br>+ `shared/visual_cognition_core.md`<br>+ 單一筆風檔（＋按需模式 2/3） | **優先採分格式 Subagent 隔離**（僅傳 `00`、`01`、`02_color_registry.json`、選 C 傳 `02c_slide_spec_lock.json`、含 D 傳上游圖檔清單、藍圖 `## 0`＋該格式分枝與該格式資料夾；E 併傳 D 共通 SSOT 與選定 `families/`）或 **單執行緒 `D➔A➔B➔C➔E` 接力備援**；黑盒呼叫 `scripts/` 引擎生成並執行對應 `03_qa.md` 與 `read_file` 實地檢查（Format C 採 `02c_slide_spec_lock.json` ➔ `Step 4A` ➔ 方案 C 三階品管）。 | **日常執行嚴禁讀取 `scripts/*.py` 原始碼**；驗收後立即 `--cleanup` 清除暫存檔；格式 D/E 配色或編碼規則變動須同步更新對應 SSOT。 |
| **5. 結案進化閉環**<br>*(Step E1～E3 & Sync)* | `git_sync_and_evolution_protocol.md`<br>+ `THEORY_ARCHIVE.md` | 查證實證文獻（T01~T26）、一鍵透過 `report_skill_feedback.py` 回報 GitHub Issues、將模式 3 勝出創意沉澱入 `shared/creative_armory/cases/`（單行寫入 `INDEX.md`）、清理已結案靈感。 | **日常閱讀與製圖階段不開啟**，僅於 Git 同步、開站或 Step E1~E3 結案進化時按需載入。 |

</details>

---

<a id="feedback"></a>

## 💬 問題回饋與授權

- **問題回報與建議**：歡迎直接前往 [GitHub Issues](https://github.com/markyang20040112-source/deep-reading-and-visual-synthesis/issues) 選擇對應分類表單提交，或於日常使用結束後透過技能內建的三通道回饋工具自動送出。
- **授權條款**：本專案採 [MIT License](./LICENSE) 釋出（`Copyright (c) 2026 Mark Yang`）。
