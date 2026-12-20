# 階段一外掛支線：純說明書設計與網站追蹤資料（GA4）防呆協定

> **單一職責與零浪費按需載入**：本檔預設 **0 讀取**。僅當進門盤點（[`../phase1_socratic_reading_guide.md`](../phase1_socratic_reading_guide.md)）偵測到 **① 只有說明書／無本機 CSV**、**② Google Sheets / Looker Studio 線上資料源** 或 **③ GA4／網站事件追蹤資料** 時才按需開啟。

---

## 一、 Stage 0 雲端資料源自動辨識

呼叫黑盒 [`../../scripts/ingest_source_material.py`](../../scripts/ingest_source_material.py)（`ingest_to_source_markdown()`）：
- **`google_doc`**：自動匯出純文字至 `00_source_article.md`，並自動解開內嵌超連結（含 Looker Studio 資料源連結）附於文末。
- **`google_sheet`**：自動匯出 UTF-8-SIG `.csv`（支援 `--sheet-name` 指定分頁），並同步記錄 `gviz/tq?tqx=out:csv` 活連網址。
- **`looker_studio`**：無法匯出靜態檔時，建立線上 BI 參考卡，直接進入下方可行性與 Format E 規劃。

---

## 二、 軌道 1｜純說明書／無實檔設計（Documentation-Only）

不以取得真實 CSV 為概念設計前提：
1. **建立「可行性清單」**：區分 **`✅ 文件已支援之分析`** vs. **`❌ 缺欄位／權數不可硬推之分析`**，明確標記 **`【文件事實】`／`【設計假設】`／`【待實檔驗證】`**。
2. **禁止捏造統計結論**：純說明書階段不得宣稱已檢視觀測值、已算出真實統計或已確認資料品質。
3. **示範資料與實檔分離**：進入 Format E 網頁原型時，呼叫 `dashboard_engine.generate_constrained_demo_data()` 產出**滿足契約約束且強制帶浮水印（`is_synthetic_demo: true`）**的示範資料檔；取得真實 CSV 後，直接呼叫 `dashboard_engine.swap_real_data()` 抽換。

---

## 三、 軌道 2｜網站追蹤與 GA4 事件流防呆守則

呼叫 `dashboard_engine.audit_data_contract(contract)`（`contract_mode: "event_tracking"`）強制攔截以下五大陷阱：

1. **不可加總指標鎖（Non-Additive）**：去重人數（`totalUsers`、`activeUsers`、`使用者總數`）**嚴禁跨頁面或跨日期直接相加（`SUM`）**，回答「人數」看去重估計值，回答「次數」才用 `eventCount`（事件計數）。
2. **導流點擊 ≠ 外部完成**：點擊 LINE、AI 助理或外連按鈕一律表述為 **「點擊／導流」**，嚴禁寫成「加入成功／使用完成」。
3. **非對稱漏斗強制分層**：若下游事件存在平台回報差異（例如 iOS 手動加入主畫面不會可靠觸發 `app_installed`），**嚴禁未依 `install_platform × install_method` 分層就直接除出全平台總轉換率**。
4. **自訂維度不回補切點**：設為 `effective_from` 且 `backfill: false` 的自訂維度，時間序列與圖註必須標示生效日切點，並如實保留 `(not set)`，不得將消失誤判為流量暴增。
5. **自建美學儀表板與未來擴充插槽**：若使用者不滿意原廠後台，可將 GA4 匯出 CSV 或經 Google Sheets 官方免費外掛同步之資料導入 Format E 自建專屬儀表板；契約支援選配 `attribution_schema` 插槽（來源媒介、AI 搜尋引薦、Search Console 欄位），供未來獨立延伸技能無縫串接。
