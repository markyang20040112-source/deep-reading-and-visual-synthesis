# Format B 輸出載體規格（Medium / 網頁純淨原生 Markdown）

> **單一職責定位（Single Responsibility）**：本檔專責 **Format B 輸出至 Medium 或網頁的純淨原生 Markdown 載體規範**，與具體寫作文體徹底解耦——**僅當 [`01_plan.md`](./01_plan.md) 選定 Medium 載體時按需載入**，並須搭配藍圖中該篇各章節所選用之 `genres/*.md` 文體模組共同執行（與 A4 PDF 載體 [`02_build_pdf.md`](./02_build_pdf.md) 100% 隔離）。
> - **筆風 `Slot 3`, `Slot 4` & `Slot 8` 穿透**：語氣與段落習慣受當前啟用筆風檔控制（[`../../shared/visual_cognition_core.md`](../../shared/visual_cognition_core.md)）；**但若章節載入 `genres/empirical_data.md`，則該章節的推論邊界、分母口徑與去誇飾紀律優先覆寫筆風檔中衝突之修辭慣例**。
> - **配圖色彩接力連動與光譜邊界**：因 Medium 專欄本身已有完整正文導讀圖表，搭配之統計圖預設推薦採**純淨標準版（`standard_rigorous`）**以免圖內海報框與正文重複敘述，並嚴守 [`../format_d_charts/02_build_core.md`](../format_d_charts/02_build_core.md)「Medium 獨立單面板色彩接力規則」。驗收見 [`03_qa.md`](./03_qa.md)。
> - **動工前藍圖硬閘門**：動筆前必檢 `02_phase2_generation_blueprint.md`，只要仍殘留任何 `[待使用者明示拍板]` 或 `[待確認分枝細節]`，**嚴禁開工**！

---

## 一、 Medium 100% 原生相容語法與免 PDF 編譯鐵律（Zero Custom HTML / Zero Tables）

1. **交付位置與免除 PDF 編譯**：
   - 存為 `reading_sessions/<YYYYMMDD_主題簡稱>/02_outputs/02_medium_article.md`（或 `02_report.md`）。
   - **嚴格免除呼叫 `scripts/pdf_report_engine.py` 編譯 A4 PDF**；若搭配 `.png` 統計圖，須逐張執行 `read_file` 視覺驗收。
2. **全面禁用 Medium 不支援語法**：
   - 為確保使用者可直接複製貼上至 `medium.com` 發布且版面正常，**全面禁用** `.card-grid-2`、`<div>` 卡片容器、`<figure>` / `<figcaption>` HTML 標籤，以及任何 **Markdown 或 HTML 表格（`|---|---|` 或 `<table>`）**！
   - 若某章節選用 [`structured_blueprint.md`](./genres/structured_blueprint.md)（如矩陣、SOP 或卡片），須轉譯為清晰的多層級條列與粗體短標結構。
3. **配圖張數與獨立單面板限制**：
   - 配圖張數依 [`01_plan.md`](./01_plan.md) 藍圖決定（可為 `0` 張純文章，或按需求搭配 `1～2` 張以上統計圖）。
   - 凡納入之統計圖皆須為**各自獨立的單面板 `300 DPI` `.png`**（例如主色系破題圖與次色系深挖圖分開成圖，**嚴禁使用 `ncols=2` 橫向並排雙子圖**）。

---

## 二、 跨文體混搭銜接與 Medium 網頁閱讀節奏（Cross-Genre Blending & Web Readability）

本載體**不綁定單一固定七步模板**，而是依據藍圖「章節 × 文體混搭表」逐章套用已載入之 `genres/*.md` 規範，同時守住網頁閱讀體驗：

1. **跨文體自然轉場（Cross-Genre Transitions）**：
   - **從敘事／情境切入數據實證（`narrative_reflection` $\rightarrow$ `empirical_data`）**：過渡句須明確點出承接對象，進入數據段落後隨即收斂誇飾標籤、鎖緊分母與推論邊界，不將戲劇化修辭帶入數字解讀。
   - **從數據／論述切入引導式結尾（`empirical_data` / `analytical_argument` $\rightarrow$ `narrative_reflection`）**：結尾先凝練收斂已釐清的層次，再拋出 1～3 個指向明確的思考問題或延伸方向；每個問題必須錨定前文已成立的事實，不憑空偷渡未驗證的新假設。
2. **網頁與手機直向掃描節奏（Mobile & Web Scannability）**：
   - 段落長度適中、視覺呼吸清楚；重要數據、結構轉折或實證判讀可透過清晰的首句路標引導閱讀。
   - **克制粗體與引言塊**：僅將 `**粗體**` 留給少數真正決定理解的核心判斷句（避免滿篇數字與整段文字都加粗）；`>` 引言塊僅在確實需要視覺停頓時選用，**嚴禁把正文或圖說已經寫過的話再放進引言塊重複一次**。
   - **標題與小標依主導文體決定**：若全篇以數據實證為主導，主標採中性關鍵事實＋分析視角（去聳動、去預設罪名、不強塞副標），並避免「第一幕～第四幕」劇場式分幕；篇幅精簡時可不硬拆小標，改靠段落首句推動閱讀。
3. **正文數字精度雙選項執行規則（`[004]` — 依藍圖拍板擇一）**：
   - **直覺約數（Medium／大眾專欄推薦）**：散文正文百分比取整數或自然成數、大額金額與人數規模進位為好讀約數（精確小數與個位數留給圖表標籤與圖註承載）；完稿後預設執行 `--verify-medium` 自動偵測並提示未進位小數百分比或未進位千分位金額。
   - **精確實數（學術／法律／稽核報告推薦，僅於藍圖明選時啟用）**：正文保留原始精確小數與統計檢定值，不強制進位；於執行 `--verify-medium` 驗收時加傳 `--exact-numbers` 旗標關閉約數提醒。

---

## 三、 文末「註」／參考資料來源分離計字 ＋ 彈性字數檢驗

```python
# === scripts/verify_visual_outputs.py Black-Box API ===
from verify_visual_outputs import (
    verify_medium_article_words,  # (md_path_or_text, min_body_words=None, max_body_words=None, min_charts=None, max_charts=None, require_hr_footer=False, exact_numbers=False) -> dict
    verify_source_citations,      # (md_path_or_text, sources_ledger_path) -> dict (選配：僅使用者明確要求對外標註 [S#] 時使用)
)
```

1. **水平分隔線 `---` 隔離文末「註」與參考資料來源**：
   - 若文章涉及實證數據、統計口徑限制或引用外部公開資料集，於正文結尾後加上 `---` 水平分隔線，依序放置精簡的 **「註」**（集中交代資料年份、母體範圍、不可混算提醒與原圖用語限制）與 **「參考資料來源」**。
   - **來源正確性與溯源帳本邊界鐵律**：列出實際引用之**原始官方發布機關與資料集正式名稱**（**絕對禁止將使用者自己生成的《資料說明書》寫成資料來源！**）；每筆資料集下方附上 **1. 官方資料集網址**、**2. 資料涵蓋期間**。若本案啟用 `00_sources_and_citations.md` 嚴格溯源防幻覺模式，**預設僅對內核實不強印 `[S#]`**；唯有使用者明確要求對外標註 `[S#]` 時，始於正文與文末保留 `[S#]` 並在 QA 呼叫 `verify_source_citations()` 驗查有無孤兒編號。
2. **彈性字數邊界與分離計字規則（無寫死上限，以去冗餘為核心）**：
   - `---` 上方之**正文（含標題、內文段落、引言塊與圖片替代文字）**與 `---` 下方之「註／參考資料來源」分離計算。
   - **不預設固定字數上限**：僅當使用者於本次任務明確指定字數下限或上限時，才於執行 `verify_medium_article_words(...)`（或 CLI `python scripts/verify_visual_outputs.py --verify-medium 02_medium_article.md [--min-words N] [--max-words M] [--exact-numbers]`）時傳入對應邊界驗證；未指定時工具僅統計真實字數並驗證原生語法，篇幅精煉度由 [`03_qa.md`](./03_qa.md) 的**冗餘字數偵測**把關。
   - 完稿後於文稿最底部（或交付報告）附上雙軌統計：`📊 字數統計：正文共 XXX 字（不含文末註與來源；若含文末共 YYY 字）。`

---

## 四、 課堂繳交區塊（僅於課堂作業情境選配）

若本次任務屬於課堂作業並已完成 [`03_qa.md`](./03_qa.md) 驗收，依 **[`../../setup/git_sync_and_evolution_protocol.md`](../../setup/git_sync_and_evolution_protocol.md)** 第三節規範推送紀錄與產出後，於回覆結尾輸出課堂格式繳交區塊（**不附掛 `02_phase2_generation_blueprint.md` 連結**）：

```text
{學號} {姓名}
{您的 medium.com 報導連結}
{您在 Gemini 網頁版製作資料說明書的分享連結 (AI 對話 1)}
https://github.com/markyang20040112-source/deep-reading-and-visual-synthesis/blob/main/reading_sessions/<YYYYMMDD_主題簡稱>/01_phase1_socratic_log.md
```
