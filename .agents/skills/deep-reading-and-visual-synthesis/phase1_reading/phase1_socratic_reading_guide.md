# 第一階段：進門前期對齊、素材分流與深度探索總路由 (Phase 1 Router)

> [!CAUTION]
> **階段一四大運作鐵律**：
> 1. **進門先對齊、禁猜流**：Stage 0 盤點後先亮「進門前期對齊卡」，**依目標動態決定深度與外掛開關**；除明選 Fast-Track，禁未確認即輸出罐頭摘要或圖表！
> 2. **零浪費按需載入**：本檔為輕量總路由（`<= 8KB`）。對齊後**僅載入唯一核心子協定**（[`mode1`](./mode1_article_socratic_protocol.md) 或 [`mode2`](./mode2_dataset_codebook_protocol.md)）與**已開啟之外掛支線**（`modules/*.md`，未選 **0 讀取**）；嚴禁預讀 `../shared/` 或 `../formats/`（唯軌道 C 按需連動 [`family4`](../formats/format_d_charts/families/family4_distribution_and_density.md)）。
> 3. **骨架先建、每輪覆寫**：進首次討論即建 `01_phase1_socratic_log.md` 骨架（未及章節填 **`（待討論）`**），每輪即時覆寫；純記 Phase 1，不回寫 Phase 2、不附 `02` 連結。
> 4. **靈感暫存**：優化靈感僅寫入 `reading_sessions/_pending_skill_inspirations.md`（見 [`../SKILL.md`](../SKILL.md) 鐵律第 5 條），禁中斷或私自改檔。

---

## 一、 Stage 0：素材物理正規化與多檔歸檔

收到任何素材或問題先執行唯讀盤點與正規化歸檔：
- **網頁 URL / YouTube / Google Docs·Sheets·Looker Studio / 本機 `.pdf` / `.docx`**：呼黑盒 [`../scripts/ingest_source_material.py`](../scripts/ingest_source_material.py) 轉存 `reading_sessions/<YYYYMMDD_主題簡稱>/00_source_article.md`（多檔入 `00_drive_source_files/` 並建總索引；Sheet 另存 `.csv`；遇阻回報 `BLOCKED_OR_TOO_SHORT` 請補貼）。
- **單份或多份 `.csv` 資料集**：原始 CSV **原封不動**存入 `data/<原檔名>.csv`；嚴守 **1 CSV : 1 獨立說明書**（`data/<原檔名>_說明書.md`），多表專案於 `00_source_article.md` 建立多資料集總覽、串表主鍵與跨表口徑差異索引。若偵測到缺說明書，於下方進門對齊自動提示說明書前置支線。
- **純文字／僅主題**：直存 `00_source_article.md`（無素材可建議自動蒐集）。遇 **$\ge 15$ 份文獻／$> 10$ 萬字／整座 Codebase**，呼叫 `corpus_graph_bridge.py assess` 提示語料圖譜支線；遇 **B 站／V2EX／跨社群連結或無字幕轉錄**，先問再依 `auto_research` 代裝 Agent-Reach（禁偷裝）。

---

## 二、 Gate 1：進門前期對齊卡（動態定流 ＋ 進階開關預設詢問／智慧判斷）

Stage 0 後**先輸出精簡對齊卡**（附推薦預設，回「照推薦」或微調即可推進）：
1. **📦 素材盤點（3～4 行）**：簡述檔案／主題與缺口（缺說明書、口徑差異或需零幻覺題材）。
2. **🎯 目標與討論節奏**：確認目標並**動態定流**：
   - **完整深度引導**（五步思辨／三迴路）；
   - **依目標聚焦討論**（聚焦 1～2 輪關鍵論點或數據驗證即收斂）；
   - **跳過討論直接生成（Fast-Track）**（直走第五節路標交棒階段二）。
3. **🛡️ 進階保護與前置協助（未選 0 讀取；依情境智慧建議）**：

| 外掛支線開關（中文名稱） | 一句話白話定義 | 開啟後對流程與產出的具體影響（未選 0 讀取） |
| :--- | :--- | :--- |
| **嚴格溯源防幻覺**<br>[`citation_vault`](./modules/citation_vault_protocol.md) | 鎖可信範圍建帳本防幻覺 | 建 `00_sources_and_citations.md`（A 權威公開 / B 僅本機 / C 白名單網域）；**預設僅對內核實**，按需對外標 `[S#]`。*(法律／政策／財審建議)* |
| **自動補充蒐集資料**<br>[`auto_research`](./modules/auto_research_protocol.md) | 依指定範圍主動查權威資料 | 對齊子題、網域與筆數上限 ➔ 擷取歸檔 ➔ 勾選納入討論（與範圍 B 互斥）。*(僅給主題／缺對照建議)* |
| **CSV 說明書雙軌**<br>[`codebook_prep`](./modules/codebook_prep_protocol.md) | 缺說明書 CSV 體檢建檔 | 軌 1 本機 1:1 `.md`；軌 2 省 Token 外包提示詞包。*(缺說明書提示)* |
| **純說明書/追蹤防呆**<br>[`doc_only_and_tracking`](./modules/doc_only_and_tracking_protocol.md) | 無 CSV 或 GA4 事件流防呆 | 建可行性清單、禁加總去重人數、非對稱漏斗分層與示範資料生成。*(無 CSV/GA4 建議)* |
| **超大量語料圖譜**<br>[`corpus_graph`](./modules/corpus_graph_protocol.md) | 跨篇／Codebase 圖譜索引 | **預設不裝**；僅 $\ge 15$ 檔／$> 10$ 萬字選開（優先外部 API/Ollama），隔離於 `00_graphify_index/`。 |

4. **🔒 鎖定共識開工**：確認後以 3～5 行摘要本次目標、討論節奏與啟用開關，立即僅載入對應子檔開工。

---

## 三、 素材型態與核心子協定分流（二擇一按需載入）

| 偵測素材型態 | 原始歸檔方式 | 唯一載入核心子協定 |
| :--- | :--- | :--- |
| **文獻／多檔診斷包／跨篇統整**<br>*(單篇文章論文、多檔評分診斷包、跨篇綜合統整)* | 單篇存 `00_source_article.md`；多檔入 `00_drive_source_files/` 並建總索引 | 👉 [`./mode1_article_socratic_protocol.md`](./mode1_article_socratic_protocol.md)<br>依前期對齊執行完整五步思辨（防卸載 ➔ 認知診斷 ➔ 理論對齊 ➔ 雙維詰問 ➔ 跨域類比 ➔ 零刪減收斂）或客製聚焦對談。 |
| **結構化數據集（單／多份 CSV ＋ 說明書）**<br>*(數據敘事專欄、統計探索與 10 大分配導學)* | 原檔唯讀入 `data/<名>.csv`；說明書 1:1 存 `data/<名>_說明書.md`（多表於 `00_source_article.md` 建總索引） | 👉 [`./mode2_dataset_codebook_protocol.md`](./mode2_dataset_codebook_protocol.md)<br>執行 Read–Analyze–Discuss 三迴路（黑盒 0 Token 分流、純明細極值、五種證據標籤、三軌探索菜單、製圖條件全預填與單故事收斂）。 |

---

## 四、 `01_phase1_socratic_log.md` 骨架先建與逐輪增量覆寫

- **建檔與覆寫**：完成前期對齊（數據任務為 Read/Analyze 完畢）即建骨架：填妥標頭（建立日、素材與 CSV 路徑、前期對齊目標與討論節奏、是否開啟 `00_sources_and_citations.md`、前序連結）與第 1 節基準，其餘章節先明填 **`（待討論）`**（單故事／分配導學第 4 節標 `（本情境豁免）`；前期對齊略過之步驟標 `（依前期對齊略過）`），每輪問答即時覆寫，收斂後狀態改 `已完成`。換裝置同步時先寫入最新進度再推送。
- **固定五節結構**：`## 1. 前期對齊共識與錨點／數據三層分流基準` ➔ `## 2. 先備直覺／數據敘事起手式（軌道 A/B/C）` ➔ `## 3. 深度詰問推演／製圖 6 條件全預填與消歧` ➔ `## 4. 跨領域類比與抽象系統基模` ➔ `## 5. 最終收斂架構（零刪減雙群組 或 單一故事線收斂）`。

---

## 五、 階段轉換路標（轉換 1：階段一 ➔ 階段二主幹交接）

階段一收斂定稿（或 Fast-Track 確認素材後），向使用者輸出精簡 3 行轉場路標，隨即開啟 [`../shared/router.md`](../shared/router.md)：
- **✅ 剛完成**：已完成階段一素材歸檔與討論收斂，紀錄已保存於 `01_phase1_socratic_log.md`（若開啟溯源則同步鎖定 `00_sources_and_citations.md`）。
- **📍 目前階段**：進入【階段二主幹：選擇產出格式與整體定裝】。
- **👉 下一步待拍板**：立即依 [`../shared/blueprint_template.md`](../shared/blueprint_template.md) 建立 `02_phase2_generation_blueprint.md` 骨架，請你明示拍板【格式 A～E ＋ 視覺風格光譜／敘事筆風／分層配色】清零 **`[待使用者明示拍板]`**，再進各選定格式 `01_plan.md` 清零 **`[待確認分枝細節]`**（藍圖殘留任何佔位符前嚴禁開工或派 Subagent！）。
