# 階段一外掛支線：嚴格溯源與防幻覺引用帳本協定（Citation Vault & Strict Grounding Protocol）

> **單一職責與零浪費按需載入（Zero-Waste Lazy Loading）**：本檔為階段一獨立外掛支線，**預設 0 讀取**；僅當進門前期對齊（[`../phase1_socratic_reading_guide.md`](../phase1_socratic_reading_guide.md)）經使用者選擇或高風險領域智慧建議開啟「**嚴格溯源防幻覺**」時才按需載入（適用法律條文、政策法規、財務審計、醫療實證或任何零幻覺容忍任務）。

---

## 一、 三種資料來源範圍約束（Scope Lock — 開啟時即鎖定，全程硬執行）

開啟本模組時，必須先與使用者鎖定下列三種範圍之一，並寫入帳本標頭：

| 範圍模式 | 允許採信來源 | 嚴格禁止行為 |
| :--- | :--- | :--- |
| **範圍 A｜權威公開來源（預設）** | 本機已提供檔案 ＋ 經實地查證之官方機關／法規／學術權威公開資料 | 嚴禁引用未查證之二手部落格或靠模型記憶憑空補齊條文與數字 |
| **範圍 B｜僅限本機已提供檔案（零連網）** | **100% 僅限**使用者本次提供並歸檔之本機檔案與文字 | 嚴禁發動任何網路搜尋或混入外部知識；本機未載明者一律明答 `【未查得】` |
| **範圍 C｜白名單網域／範圍鎖定** | 本機已提供檔案 ＋ **僅限使用者指定之網域或資料庫**（如 `law.moj.gov.tw`、`judicial.gov.tw`、`gov.tw`） | 超出白名單之檢索結果一律拒絕入帳與採信，並如實回報缺口 |

---

## 二、 來源帳本檔案規範（`00_sources_and_citations.md`）

1. **建立時機與路徑**：與 `01_phase1_socratic_log.md` 骨架同步建立於 `reading_sessions/<YYYYMMDD_主題簡稱>/00_sources_and_citations.md`。
2. **五種標準證據標籤**：每筆來源嚴格標記 `【官方已說明】`、`【檔案觀察】`、`【推論待確認】`、`【未查得】` 或 `【不適用】`。
3. **標準帳本結構**：
   ```markdown
   # 【嚴格溯源來源帳本】<專案主題>
   - **建立時間**：YYYY-MM-DD | **來源範圍約束**：範圍 A (權威公開) / 範圍 B (僅限本機) / 範圍 C (白名單：`<網域清單>`)
   - **對外成品標註模式**：僅對內防幻覺（預設） / 依使用者或格式要求對外標註 `[S#]` 與來源清單

   | 編號 | 來源名稱／法條／資料集 | 位置（官方網址或本機檔名與段落/頁碼） | 擷取／查詢日期 | 證據標籤 | 核心摘錄與適用邊界 |
   | :---: | :--- | :--- | :---: | :---: | :--- |
   | `[S1]` | ... | `00_source_article.md` §1 或 `https://...` | YYYY-MM-DD | `【官方已說明】` | ... |
   ```

---

## 三、 對內防幻覺 vs. 對外標註雙層邊界

1. **對內強制核實（預設啟用，杜絕幻覺）**：
   - Phase 1 討論與 Phase 2 生成底稿時，凡涉及具體法條、統計數據、官方定義或關鍵引述，AI 皆須在內部核對 `00_sources_and_citations.md` 內確實存在對應之 `[S#]` 條目。
   - 若某項關鍵細節在帳本中不存在且於允許範圍內無法查得，必須直接標示 **`【未查得】`** 並請使用者補充，**嚴禁猜測或用訓練記憶填補**。
2. **對外不硬印編號（預設潔淨閱讀，按需開啟）**：
   - **除非使用者明確要求在成品中標註出處（如法律意見書、學術引註），或目標格式本身規範需要（如 Medium 文末官方資料集來源欄）**，否則不在最終報告、圖表或簡報正文強行印出 `[S1]`、`[S2]` 編號，避免破壞閱讀體驗。
   - 若啟用對外標註，Phase 2 完稿後可呼叫黑盒腳本 [`../../scripts/verify_visual_outputs.py`](../../scripts/verify_visual_outputs.py) 驗證零孤兒編號：
     ```bash
     python .agents/skills/deep-reading-and-visual-synthesis/scripts/verify_visual_outputs.py --verify-citations "<產出.md>" --sources-ledger "<00_sources_and_citations.md>"
     ```

---

## 四、 對話中動態補源迴路與 Phase 2 交接

1. **動態補源（Mid-Session Source Append）**：討論途中若使用者提供新文件、貼上新法條或要求補查資料，立即執行：
   - ① 核對是否符合已鎖定之範圍約束（範圍 B 禁止連網；範圍 C 限白名單網域）；
   - ② 長原文透過黑盒 [`../../scripts/ingest_source_material.py`](../../scripts/ingest_source_material.py) 轉存 `00_drive_source_files/`；
   - ③ 依序追加 `[S(N+1)]` 寫入 `00_sources_and_citations.md`，隨即無縫續談。
2. **Phase 2 藍圖與 Subagent 透傳**：進入 Phase 2 時，將「嚴格溯源：開啟（範圍 A/B/C）＋ 對外標註（關閉／開啟）」寫入 `02_phase2_generation_blueprint.md` 的 `## 0. 主幹全域錨點`（參見 [`../../shared/blueprint_template.md`](../../shared/blueprint_template.md)）；若派發 Subagent 建構分枝，封包必附 `00_sources_and_citations.md`。
