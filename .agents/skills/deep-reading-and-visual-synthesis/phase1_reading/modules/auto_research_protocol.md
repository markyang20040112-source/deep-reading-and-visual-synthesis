# 階段一外掛支線：自動補充蒐集資料協定（Auto-Research & Source Gathering Protocol）

> **單一職責與零浪費按需載入（Zero-Waste Lazy Loading）**：本檔為階段一獨立外掛支線，**預設 0 讀取**；僅當使用者「僅提供主題／問題」或「已有主檔但經進門前期對齊（[`../phase1_socratic_reading_guide.md`](../phase1_socratic_reading_guide.md)）同意由 AI 先自動蒐集外部背景、法規或對照資料」時才按需載入。
> - **範圍衝突護欄**：若同時啟用 [`./citation_vault_protocol.md`](./citation_vault_protocol.md) 且鎖定 **範圍 B（僅限本機檔案、零連網）**，本模組自動停用，絕不擅自連網檢索。

---

## 一、 第一步：檢索範圍與收錄上限對齊（防盲搜爆上下文）

執行任何外部檢索前，先確認以下三項（若進門前期對齊已拍板則直接承襲）：
1. **聚焦子題**：將使用者需求拆為 `2～3` 個具體待查問題，避免無邊界發散。
2. **網域與權威層級**：
   - 若啟用嚴格溯源之 **範圍 C（白名單網域鎖定）**，檢索與收錄 **100% 嚴格受限於指定網域**（例如 `law.moj.gov.tw`、`gov.tw`）。
   - 未鎖定白名單時，優先檢索一手官方機關、法規資料庫、統計發布平臺、同儕審查期刊與原始研究報告。
3. **收錄筆數上限**：預設精選 **`3～6` 筆**高權威核心來源（可由使用者調整），避免上下文過載。

---

## 二、 第二步：背景擷取、去噪歸檔與證據分級

1. **長原文黑盒歸檔**：對可存取之網頁、PDF 或逐字稿，優先呼叫黑盒腳本 [`../../scripts/ingest_source_material.py`](../../scripts/ingest_source_material.py) 將正文轉存至 `reading_sessions/<YYYYMMDD_主題簡稱>/00_drive_source_files/`，避免將原始網頁雜訊灌進主對話。若同時開啟嚴格溯源之 **範圍 B（零連網）** 或 **範圍 C（白名單網域）**，呼叫 `ingest_url_to_markdown` 時**必須傳入 `allow_jina_fallback=False`**（停用公開 JS 頁之 `r.jina.ai` 外部轉換保底）。
2. **遇阻如實回報**：若目標頁面遇登入牆、付費牆或反爬阻擋回傳 `BLOCKED_OR_TOO_SHORT`，嚴禁臆測頁面內容，須標記 `【未查得】` 並記錄障礙原因，待下一步請使用者手動貼上或更換來源。
3. **統一入庫登記**：
   - 若同時開啟嚴格溯源，將全部候選來源依 `[S1]`、`[S2]`... 寫入 `00_sources_and_citations.md`；
   - 若未開啟嚴格溯源，將候選來源清單整理寫入 `00_source_article.md` 之來源索引區；
   - 每筆皆須標明**發布機關／網站、涵蓋日期、證據標籤（`【官方已說明】`／`【檔案觀察】`／`【推論待確認】`／`【未查得】`）與一句話核心重點**。

---

## 三、 第三步：候選來源審核閘門（勾選後才進入思辨）

向使用者展示精簡的「**已蒐集候選來源審核表**」（編號、標題／機關、重點、證據標籤、存檔路徑），詢問：
- **全部納入並開展討論**；
- **剔除特定不相關來源**；或
- **針對某缺口再補搜 1～2 筆**。

獲使用者確認後，鎖定 `00_source_article.md`（及 `00_sources_and_citations.md`），隨即返回 [`../phase1_socratic_reading_guide.md`](../phase1_socratic_reading_guide.md) 進入已對齊之討論流程或 Phase 2。

---

## 四、 選配跨平台擷取器：Agent-Reach（預設建議不安裝，遇缺口時先問再代裝）

1. **觸發範圍**：僅於「未鎖定範圍 B 零連網」，且使用者丟入 **B 站 / V2EX / 跨社群平台連結**、需 **YouTube 關鍵字搜尋或無字幕語音轉錄**、或一般公開工具無法補齊缺口時，才主動檢查本機有無 `agent-reach` CLI。
2. **先問再代裝（絕不偷裝）**：
   - 若偵測到本機未安裝 `agent-reach`，須先向使用者說明：**「本機尚未安裝選配外部工具 Agent-Reach（MIT 開源、僅啟用免登入公開渠道、不碰帳號密碼）。要我現在幫您安裝（約 30 秒）並接續抓取，還是由您手動貼上內文？」**
   - 若使用者同意且環境具備終端執行權限，**嚴格使用官方 GitHub Release 安裝**（必要時先裝免管理員權限的 `uv`）：
     ```bash
     # Windows / macOS / Linux（皆透過 uv）
     uv tool install --upgrade https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip
     agent-reach setup
     ```
   - > **⚠️ 防假包警告**：PyPI 上名為 `agent-reach` 的套件**並非**官方專案，**嚴禁執行 `pip install agent-reach`**！
   - 採保守免登入模式：預設**不安裝專用瀏覽器、不複製 Chrome Cookie、不索取密碼**；安裝完成後立刻接著抓取並歸檔進 `00_drive_source_files/`（若遇無終端權限或使用者拒絕安裝，則優雅退回手動貼上）。
