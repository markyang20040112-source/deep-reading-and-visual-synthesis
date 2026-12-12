# 階段一外掛支線：CSV《資料說明書》前置雙軌協定（本機自建 vs. 省 Token 外包提示詞包）

> **單一職責與零浪費按需載入（Zero-Waste Lazy Loading）**：本檔為階段一獨立外掛支線，**預設 0 讀取**；僅當進門盤點（[`../phase1_socratic_reading_guide.md`](../phase1_socratic_reading_guide.md)）偵測到使用者提供單份或多份 `.csv` 原始檔、但**尚未附帶對應之《資料說明書（Data Codebook）》**時才按需載入（**本省 Token 外包機制專用於 CSV 資料說明書，不套用於一般文獻 PDF**）。
> - **上游規範 100% 對齊**：
>   - [Gemini `dataset-documentation` Skill](https://gemini.google.com/customize/skills/d/1ghTlxoCHP_uLZSR9whWuD3Il96IzuuD5?usp=sharing)
>   - [《資料集說明文件與品質稽核規範 (Master Prompt)》](https://hackmd.io/@Markyang2004/Sye405g2zl)
>   - [《資料集說明書模板 (六節範本)》](https://hackmd.io/@Markyang2004/BkcODE3TMe)

---

## 一、 共通前置動作：原始檔唯讀歸檔 ＋ 黑盒 0 Token 技術體檢

1. **原始 CSV 絕對唯讀歸檔**：所有原始 CSV **原封不動**存入 `reading_sessions/<YYYYMMDD_主題簡稱>/data/<原檔名>.csv`，嚴禁改動原檔，亦嚴禁直接以 LLM 讀取原始 CSV 內容。
2. **黑盒 0 Token 技術體檢**：對每一份缺少說明書的 CSV 呼叫 [`../../scripts/hcl_color_engine.py`](../../scripts/hcl_color_engine.py) 之 `inspect_csv_for_codebook()`：
   ```python
   from hcl_color_engine import inspect_csv_for_codebook

   info = inspect_csv_for_codebook("reading_sessions/<YYYYMMDD_主題簡稱>/data/<原檔名>.csv")
   # 回傳：has_utf8_bom, candidate_encodings, recommended_encoding, row_count, col_count,
   #       raw_headers, cleaned_headers, header_issues, header_collisions, irregular_rows,
   #       column_profiles (leading_zero_code_like, observed_na_tokens, observed_min/max...),
   #       candidate_subtotal_labels, candidate_other_labels, summary_markdown
   ```
3. **展示體檢摘要並二擇一分流**（若進門前期對齊已拍板軌道則直接執行）：
   - **軌道 1｜本機自動生成《資料說明書》**：直接在本對話依嚴謹六節規範與必問閘門產出 `data/<原檔名>_說明書.md`。
   - **軌道 2｜輸出「省 Token 外包提示詞包」**：附帶剛掃出的 0 Token 技術體檢摘要，一鍵複製貼給 Gemini 網頁版生成 `.md` 說明書後拿回來無縫續跑。

---

## 二、 軌道 1：本機自動生成《資料說明書》（嚴守 1 CSV : 1 獨立 `.md`）

### 1. 開工前未知資訊強制提問閘門（嚴禁猜填與搶跑）
比對 `inspect_csv_for_codebook()` 實測結果與使用者已提供的官方連結／文字，將仍無法確定的關鍵資訊整理成結構化清單主動提問（多檔時區分「共通問題」與「各 CSV 專屬問題」）：
- 缺少之官方來源網址或官方說明文件；
- 本次**資料下載日期**、資料版本／所屬年度（**上傳時間或分析日期絕不可冒充下載日期**）；
- 使用者端實際取得方式（手動下載／API／爬蟲）與是否曾前處理；
- 業務／研究背景與預期使用者；
- 授權條款、安全分級或法規限制（公開可下載不等於已授權所有用途）；
- 檔內無說明之縮寫欄名、代碼枚舉、單位或特殊符號含義。

> **停頓鐵律**：收到使用者補齊或明言「不知道／略過」前，**嚴禁**先行撰寫六節草稿或輸出 `.md` 檔。回答不知道之項目一律標為 `【未查得】` 並列入文末待查表。

### 2. 一對一獨立 `.md` 結構與證據紀律
每份 CSV 產出獨立檔案 `reading_sessions/<YYYYMMDD_主題簡稱>/data/<原檔名>_說明書.md`（嚴禁將多份 CSV 合併為單一說明書），全文嚴格套用五種標準證據標籤（`【官方已說明】`、`【檔案觀察】`、`【推論待確認】`、`【未查得】`、`【不適用】`），包含：
1. **頂部讀取提示**：採用與候選編碼、是否帶 UTF-8 BOM、首欄 `KeyError` 風險、精確列欄數與解法。
2. **六大核心章節**：
   - `1. 標題與概述`（正式名稱、識別碼、2–3 句摘要、維護者、細分資料年度／平臺更新日／下載日、研究背景與對象）；
   - `2. 資料蒐集方法`（目標母體、抽樣邊界、地理層級、工具管道、時間跨度與頻率、混合層級與合計／其他列實測標籤與筆數）；
   - `3. 資料清洗與前處理血統`（嚴格分開記錄「機關端歷程」與「使用者端操作」，不可用本次檢查取代未知機關歷程）；
   - `4. 資料字典`（至少 8 欄：`原始欄名、定義、讀取型態、可否為空（官方規格）、單位、本檔觀察 Min/Max/缺漏、官方合法值/格式/枚舉、證據與來源`；零缺漏不得推定 `NOT NULL`）；
   - `5. 使用限制與授權`（實際授權名稱與連結、安全分級、法規遵循、允許與禁止事項）；
   - `6. 已知限制與外推邊界`（至少 2 組 `限制 → 受影響的分析或不能支持的結論`，主動檢驗生態謬誤、合計列重複計數與涵蓋偏差）。
3. **經實測驗證之 Python 防呆載入與三層互斥分流程式碼**：直接以實際檔名、編碼與標籤撰寫並在本機執行驗證（編碼探測、欄名清理與撞名中止、`dtype=str` 保前置零、安全轉型、互斥分流 `assert` 守恆與分析防呆提醒）。
4. **文末兩表**：① **證據與待查修訂表**（列出所有 `【未查得】` 與 `【推論待確認】`）；② **快捷追問指令表**（定義 `/audit [欄名]` 與 `/export`）。

### 3. 多 CSV 總索引歸檔與交接
- **多份 CSV**：於 `00_source_article.md` 建立多資料集總覽索引（列出每份 `data/<名>.csv` 對應之 `data/<名>_說明書.md`、串表主鍵與跨表口徑差異警示）。
- **單份 CSV**：同步於 `00_source_article.md` 留存或對齊連結，隨即進入 [`../mode2_dataset_codebook_protocol.md`](../mode2_dataset_codebook_protocol.md) 展開數據敘事三迴路！

---

## 三、 軌道 2：產出「省 Token 外包提示詞包」（貼往 Gemini 網頁版生成後攜回）

直接將 `inspect_csv_for_codebook()` 產出的客觀技術體檢結果組裝為下列一鍵複製區塊交付使用者，並暫停等待攜回說明書：

```markdown
【建議搭配外部技能】：打開 Gemini 網頁版 `dataset-documentation` 技能
（https://gemini.google.com/customize/skills/d/1ghTlxoCHP_uLZSR9whWuD3Il96IzuuD5?usp=sharing）
若使用其他 AI，請一併附上稽核規範（https://hackmd.io/@Markyang2004/Sye405g2zl）與六節範本（https://hackmd.io/@Markyang2004/BkcODE3TMe）。

--- 請連同原 CSV 檔一併上傳並複製以下提示詞 ---
請依據 `dataset-documentation` 規範，為隨附 CSV 產出一對一獨立可下載之繁體中文《資料說明書》(.md)。

【本機預檢客觀事實（供加速核對，請仍以實檔為準）】
<直接貼入 inspect_csv_for_codebook() 產出之 summary_markdown>

【我先補充的背景資訊（未填者請於開工前向我提問，不知道者標為【未查得】）】
- 官方資料集網址：[請補填，或填「待補充」]
- 本次資料下載日期：[YYYY-MM-DD]
- 取得方式與是否曾前處理：[例：手動下載原檔未改動]
- 研究目的與預期讀者：[請補填]
```

- **無縫攜回續跑**：使用者將外部生成之 `data/<原檔名>_說明書.md`（若為課堂作業可附 `{AI 對話 1}` 分享連結）放回專案並告知後，立即切入 [`../mode2_dataset_codebook_protocol.md`](../mode2_dataset_codebook_protocol.md) 執行「讀取—分析—討論」三迴路！
