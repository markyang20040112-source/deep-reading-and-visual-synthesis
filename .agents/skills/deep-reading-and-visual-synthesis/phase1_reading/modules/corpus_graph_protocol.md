# 獨立可選支線｜超大量語料圖譜前處理協定 (Massive Corpus Graph Protocol)

> **單一職責與零浪費隔離**：本檔於 Gate 1 **未開啟時 0 讀取**。專責在投入超大量多檔文獻或整座程式碼庫時，透過黑盒橋接器 [`../../scripts/corpus_graph_bridge.py`](../../scripts/corpus_graph_bridge.py) 選配調用外部開源工具 [Graphify](https://github.com/Graphify-Labs/graphify)（Apache-2.0 License，社群獨立 CLI 整合，本倉庫不含亦未修改其原始碼）建立受私人空間隔離的跨篇知識圖譜索引。

---

## 一、 觸發門檻與「預設不建議安裝」原則

1. **高門檻觸發條件**（符合任一項才於 Gate 1 主動建議開啟）：
   - 一次投入 **$\ge 15$ 份文獻／PDF／筆記**；
   - 預估語料總字數 **$> 10$ 萬字**；
   - 輸入為**完整程式碼庫（Codebase）**進行跨模組架構深讀。
2. **一般場景嚴守極簡**：單篇或 $< 15$ 份文獻直接使用原生 `00_drive_source_files/` 與 `00_source_article.md` 總索引即可。**本支線預設不建議一般使用者事先安裝 `graphifyy`**，僅於確有上述需求時再按需安裝。

---

## 二、 Step 1｜環境檢查與建圖三軌選擇（防狂燒 AI IDE 流量優先序）

先呼叫黑盒橋接器檢查環境與規模（**嚴禁直接下 `graphify antigravity install` 掛入全域 Hook**）：
```bash
python .agents/skills/deep-reading-and-visual-synthesis/scripts/corpus_graph_bridge.py check
python .agents/skills/deep-reading-and-visual-synthesis/scripts/corpus_graph_bridge.py assess "<來源資料夾>"
```

依檔案類型與環境狀態向使用者明確呈報選項，待確認後執行：
- **情境 1｜純程式碼庫為主（`is_code_dominant == true`）**：
  - 本地 Tree-sitter AST 解析（`build --code-only`），**免 API Key、零 LLM 流量**，最省資源。
- **情境 2｜超大量文件／PDF／文章（需語意萃取，嚴格依以下優先序詢問）**：
  1. **【首選推薦】軌 A｜外部 API Key 或本機 Ollama（不吃目前 AI 工具額度）**：
     - 優先詢問並推薦設定獨立 API Key（如 `GEMINI_API_KEY`、`OPENAI_API_KEY`、`ANTHROPIC_API_KEY`、`DEEPSEEK_API_KEY`）或使用本機 Ollama，呼叫 `build <source_dir> <session_dir>` 無頭背景建圖，避免在對話視窗內狂燒 AI IDE 額度。
  2. **【次選備案】軌 B｜直接使用目前正在用的 AI 工具（免 API Key，消耗目前 AI 額度）**：
     - 若使用者暫無外部 API Key 且明確希望直接用當前 AI 助理處理：先跑 `plan-chunks <source_dir> <session_dir>` 切分批次，**必須先向使用者明示總檔案數、總批次數（`total_chunks`）與「將消耗目前 AI 對話／Subagent 額度」之提醒**，獲點頭同意後才依 `chunk_plan.json` 的 Schema 寫出 `chunk_*.json`，再呼叫 `assemble <source_dir> <session_dir>` 產出標準圖譜。
  3. **【零安裝保底】軌 C｜退回 `deep-reading` 原生總索引模式**：
     - 若使用者不想安裝 `graphifyy` 亦不欲花費額度，直接改走原生 `00_drive_source_files/` 目錄歸檔＋手動優先挑選核心章節深讀。

---

## 三、 Step 2｜輸出隔離與 Phase 1 總索引銜接

1. **物理隔離鎖定**：`corpus_graph_bridge.py` 已於程式內強制設定 `GRAPHIFY_OUT=<session_dir>/00_graphify_index`，所有 `graph.json`、`GRAPH_REPORT.md`、`graph.html` 與 `.chunks/` 皆落在受 `.gitignore` 保護的私人 Session 資料夾內，**絕不會寫入公開倉庫根目錄**。
2. **回寫總索引**：建圖完成後讀取 `00_graphify_index/GRAPH_REPORT.md`，將核心樞紐概念（God Nodes）、社群分區（Communities）與跨篇意外連結摘要寫入 `00_source_article.md` 總索引。

---

## 四、 Step 3｜蘇格拉底檢索與 `citation_vault` 防幻覺聯動

1. **按需調閱取代全文重讀**：進入 [`../mode1_article_socratic_protocol.md`](../mode1_article_socratic_protocol.md) 深度詰問時，改以黑盒指令精準查詢跨篇脈絡：
   ```bash
   python .agents/skills/deep-reading-and-visual-synthesis/scripts/corpus_graph_bridge.py query "<session_dir>" query "<問題>" --budget 2000 --depth 2
   python .agents/skills/deep-reading-and-visual-synthesis/scripts/corpus_graph_bridge.py query "<session_dir>" path "<概念A>" "<概念B>"
   ```
2. **可信度分級聯動防幻覺**：
   - 若同步開啟 [`./citation_vault_protocol.md`](./citation_vault_protocol.md)：圖譜中標記為 **`EXTRACTED`**（直接出自源檔）的關係始得列為一級事實候選並補回 `[S#]` 頁段引用；凡標記為 **`INFERRED`** 或 **`AMBIGUOUS`** 的邊，僅能作為討論假設線索，**必須回讀原始檔案核實後方可寫入 `00_sources_and_citations.md` 帳本**。
