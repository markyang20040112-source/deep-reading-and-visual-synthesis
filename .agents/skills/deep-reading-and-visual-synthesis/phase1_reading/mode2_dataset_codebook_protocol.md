# 模式 2 專屬協定：資料說明書銜接與「讀取—分析—討論」漏斗式數據敘事＆分配圖形導學引導 (Data Codebook, Funnel Data Storytelling & Distribution Tutor Protocol)

> **單一職責定位（Single Responsibility）**：本檔由 [`phase1_socratic_reading_guide.md`](./phase1_socratic_reading_guide.md) 按需路由載入，專責處理 **模式 2（純結構化數據集／CSV ＋《資料說明書 Data Codebook》數據敘事與分配圖形逐步導學）** 之「讀取（Read）— 分析（Analyze）— 討論（Discuss）」三迴路協定。
> - **上游規範無縫對接**：
>   - [《資料集說明文件與品質稽核規範》](https://hackmd.io/@Markyang2004/Sye405g2zl)
>   - [《資料說明書模板》](https://hackmd.io/@Markyang2004/BkcODE3TMe)
>   - [《每週一圖：作業範例》（課堂 Google Doc 規範）](https://docs.google.com/document/d/1ZQUB9kwHqW162xjAFyPbVNEs-kJQteMvxohhGVhCad0/edit?usp=sharing)
> - **筆風 `Slot 2` 連動**：互動討論與逐步導學解說口吻，受當前啟用筆風設定檔之 `Slot 2 (Interactive_Guidance_Tone)` 控制。

---

## 一、 迴路一：【讀取 (Read) 迴路】—— 雙平台分工、標準歸檔、繼承說明書防呆載入與兩段式安全轉型

1. **雙平台分工起手式與標準歸檔鐵律**：
   - **上游接力**：使用者會先在 Gemini 網頁版依據 HackMD 規範生成《資料說明書（Data Codebook）》（該對話分享連結 `https://g.co/gemini/share/...` 即作為作業的 `{AI 對話 1}`），再將 **① `CSV 原始檔` ＋ ② `資料說明書` ＋ ③ `使用者的提示詞（已有切入角度、想一起找故事，或要求逐步導學 10 大分配圖形）`** 輸入本專案。
   - **標準歸檔鐵律**：
     - 原始 CSV 檔案**原封不動**存入 `reading_sessions/<YYYYMMDD_主題簡稱>/data/<原檔名>.csv`（嚴守規範第 5 節「保留原始 CSV 檔案絕對不改動」）。
     - 《資料說明書》存入 `reading_sessions/<YYYYMMDD_主題簡稱>/00_source_article.md`（與輸入模式 2 完全相容）。
2. **零 CSV Token 浪費鐵律 ＋ 繼承說明書第 4 節防呆分流 ＋ 兩段式安全轉型（Two-Stage Safe Casting）**：
   - **零 CSV Token 浪費鐵律**：**嚴禁直接以 LLM 上下文讀取大型 CSV 原文消耗 Token**，一律透過背景 Python 腳本（直接黑盒呼叫 `hcl_color_engine.load_and_split_csv(csv_path, numeric_cols=...)`，自動支援 `pandas` 或內建 `csv`+`numpy` 零外部依賴 `_LiteDataFrame`）進行讀取與統計掃描，僅輸出 **200～300 字的精確統計摘要**供對話使用。
   - **繼承說明書第 4 節防呆前處理**：沿用嚴格編碼探測（`utf-8-sig` $\rightarrow$ `utf-8` $\rightarrow$ `cp950` $\rightarrow$ `big5`）、欄名首尾空白與內嵌 BOM（`\ufeff`）清理、以及初始 `dtype=str` 字串保護（防止行政區／機構代碼前置零被吞掉）。
   - **兩段式安全轉型（修補原稽核腳本遇合法空值即報錯中止的陷阱）**：
     1. **第一段（合法缺漏顯式映射）**：先對照《資料說明書》第 4 章資料字典之「可否為空（官方規格）」與「本檔觀察缺漏」，將已知合法缺漏符號（如空字串 `''`、`'-'`、`'—'`、`'...'`、`'N/A'`、`'NA'`、`'＊'`、`'*'`）顯式映射為 `np.nan`（同步統計 `NA` 筆數，並供後續圖表統一標記為 **`#D9D9D9`**；**結構性空白絕對禁止當成 0 填補**）。
     2. **第二段（嚴格數值轉型檢驗）**：對扣除已知缺漏後之其餘數值字串（先剝離千分位逗號 `,`）執行嚴格數值轉型檢驗（若仍有未知非數值字元才報錯中止並回報具體列號與原始值）。
   - **標準化三層互斥分流（Normalize 3-Way Split）**：
     - 解析說明書第 2 章與第 4 節盤點出的「混合層級與彙整列標籤」，將資料強制拆解並標準化命名為三個互斥 DataFrame：
       - `df_detail`：**純一般明細列**（例如 `資料層級 == '村里明細'`，剔除所有維度上的 `總計`、`合計`、`小計`、`計` 以及原表 `其他` 列；同時主動交代自訂研究合併單位如「中山山佳里」之處理方式）。
       - `df_other`：**原表自帶之 `其他`／`未分類` 彙整列**。
       - `df_subtotal`：**各層級之 `合計`／`總計`／`小計` 列**（含多維度交叉表中的次級小計列）。
     - 強制執行 `assert len(df_detail) + len(df_other) + len(df_subtotal) == len(df_raw)`，並用 `df_detail` 的加總（或 `groupby()` 聚合，必要時加計 `df_other`）與 `df_subtotal` 交叉驗算，**100% 杜絕「合計列混入排行或分布計算（Double Counting）」**。

---

## 二、 迴路二：【分析 (Analyze) 迴路】—— 資料字典雙模直通車、純明細極值重算、五種證據標籤與前處理血統過濾

1. **資料字典 8 欄／5 欄雙模自適應解析與「純明細 `df_detail` 極值重算」**：
   - **免重算直通車**：自動解析《資料說明書》第 4 章資料字典（同時相容規範版 8 欄與基礎模板版 5 欄），直接提取欄位業務定義、讀取型態、單位、官方枚舉值對照表（如 `0=凍結, 1=正常`），**禁止重複詢問使用者說明書已載明之基礎欄位定義**。
   - **強制在 `df_detail`（純明細）上重算 `Min / Max` 與敘事統計量**：因為說明書第 4 章記載的「本檔觀察 Min／Max」往往是針對「全檔含合計列（`df_raw`）」觀察出的數值（其 `Max` 常為全國或全市總計列），背景 Python **必須在剔除 `df_subtotal` 後的 `df_detail` 上重算真實明細 `Min / Max`**，並補算：**中位數（Median）、平均值與中位數落差（偏態 Skewness）、四分位距（IQR）、Top 4 類別集中度佔比（CR4）、以及跨欄位相關係數／同案雙指標剪刀差（$\Delta$）**。
2. **五種證據紀律標籤與第 3 章清洗血統之故事過濾器**：
   - 自動掃描說明書第 2 節／第 4 章的五種證據標籤（`【官方已說明】`、`【檔案觀察】`、`【推論待確認】`、`【未查得】`、`【不適用】`）與文末的「證據與待查修訂表」：
     - **🟢 綠燈核心主幹**：優先採用 `【官方已說明】` 與 `【檔案觀察】` 之欄位建立核心斷言標題（Assertion）。
     - **🟡 黃燈風險預警**：若某切角涉及標註為 `【推論待確認】`（如舊版 `納稅單位` 與新版 `納稅單位(戶)` 口徑對應）或 `【未查得】` 之欄位，或說明書第 3 章記載該欄位經過**離群值截斷（Winsorization）、粗粒度分箱（Binning）或遺漏值插補（Imputation）**，AI 必須主動向使用者發出方法論預警，**絕不將未查證的推論寫成鐵口直斷的結論**。
3. **立即建立 `01_phase1_socratic_log.md` 初始骨架（嚴禁拖到收斂才一次補寫）**：
   - 完成迴路一與迴路二掃描、準備進入迴路三首次互動前，**立即依 [`phase1_socratic_reading_guide.md`](./phase1_socratic_reading_guide.md) 建立 `01_phase1_socratic_log.md` 初始骨架**：寫入標頭與第 1 節（三層互斥分流驗算、`df_detail` 真實極值、偏態亮點與證據標籤），第 2、3、5 節明填 **`（待討論）`**（Medium 每週一圖／純分配導學之第 4 節標 `（本模式豁免）`）；後續迴路三每輪互動後即時覆寫對應小節。

---

## 三、 迴路三：【討論 (Discuss) 迴路】—— 漏斗式數據說故事引導（Track A/B/C）、製圖條件全預填表、原表 `其他` 列雙重消歧、第 6 章外推邊界護欄與收斂交接

1. **漏斗式數據敘事與分配導學探索（三軌起手式）**：
   - 依使用者提示詞自動切換三軌：
     - **軌道 A（使用者已有明確切入角度）**：以 `df_detail` 真實統計量驗證使用者的切角，挑出最具反差感的「黃金數字（Hook）」，並延伸推演第二層因果或交叉對比結構。
     - **軌道 B（使用者僅有初步了解與興趣，想一起從資料找故事）**：啟動 **「廣角數據雷達（EDA Story Menu）」**，由 AI 根據 Python 掃描結果主動端出 **3～4 個最具新聞感與故事張力的「候選切角選單」**（如：① **極端倍數落差與右偏平均幻覺型**、② **反直覺背離／剪刀差型**、③ **長尾資源集中型**、④ **結構拆解／背景基準分面比較型**），每個候選切角皆附上真實數據亮點供使用者挑選，再透過互動問答逐步深挖、篩選收束。
     - **軌道 C（使用者要求逐步導學分配與密度圖形 `step_by_step_tutor`）**：完成上述 `01_phase1_socratic_log.md` 骨架後，**畫第 1 張圖前仍須先依 [`../shared/router.md`](../shared/router.md) 與 [`../shared/blueprint_template.md`](../shared/blueprint_template.md) 建立 `02_phase2_generation_blueprint.md` 骨架**（鎖定 Format D `step_by_step_tutor`，完整列出三支柱所有選項並獲明示拍板清零 `[待使用者明示拍板]`，確認目標變數與 `df_detail` 口徑清零 `[待確認分枝細節]`），清零後再銜接 [`../formats/format_d_charts/families/family4_distribution_and_density.md`](../formats/format_d_charts/families/family4_distribution_and_density.md) 依序每次生成 1 張圖（直方圖 $\rightarrow$ KDE $\rightarrow$ ECDF $\rightarrow$ Q-Q $\rightarrow$ 箱形 $\rightarrow$ 小提琴 $\rightarrow$ 山脊 $\rightarrow$ 2D 直方圖 $\rightarrow$ 2D KDE 等高線 $\rightarrow$ 背景基準疊加分面比較四大案例），每張圖提供五步完整解說、即時更新 `01_phase1_socratic_log.md` 進度並停下來等待使用者回應。
2. **製圖前確認條件「全預填確認表」＋ 原表 `df_other`（「其他」列）與 `4+1` 灰色長尾（`#CBD5E1`）之雙重語義消歧**：
   - **製圖條件全預填表**：向使用者展示由《資料說明書》與 `df_detail` 自動帶入的預填表（含：① 欄位 Schema 與枚舉映射、② 單位、③ **純明細 `df_detail` `Min/Max` vs. 全檔 `Min/Max`**、④ 指標極性同質化檢核、⑤ 缺失值 `NA` `#D9D9D9` 筆數、⑥ 超界值／Winsorization 狀態），僅需使用者與 AI 討論拍板 **「故事切角與圖表模式（`editorial_storytelling` vs. `pure_dataviz`）」、「發散色階中心基準（`#F5F6F7`）」與「`4+1` 長尾聚焦策略」**。
   - **原表 `df_other` vs. `4+1` 長尾灰柱（`#CBD5E1`）消歧鐵律**：
     - **嚴禁讓原表自帶的 `其他` 列（`df_other`）混入前四大彩色主色柱，也嚴禁在同一張圖上產生兩個都叫「其他」的柱子！**
     - 當 `df_detail` 類別數 $>4$ 且原表存在 `df_other` 時，提供兩個清晰選項供使用者拍板：
       - **選項 1（純明細聚焦 ＋ 圖註揭露原表其他項）**：圖表僅繪製 `df_detail` 的 Top 4（彩色）＋ 第五類「其餘明細項目合計（`#CBD5E1`）」，並於圖表底註載明*「註：不含原表未細分之『其他』項（計 XX 筆 / 占 X%）」*。
       - **選項 2（長尾透明整併）**：將「第 5 名後之長尾明細」與「原表 `其他` 列」整併為單一 `#CBD5E1` 灰柱，並透過 `bind_qualitative_colors(..., other_label="其餘明細與原表其他項合計")` 將標籤明確命名為 **`「其餘明細與原表其他項合計」`**。
3. **第 6 章「已知限制與外推邊界」防超譯護欄 ＋ 單一故事線漏斗收斂（Single-Hook Convergence）**：
   - **防超譯與三層指標護欄**：在討論過程中，自動拿《資料說明書》第 6 章列出的**「生態謬誤（Ecological Fallacy，嚴格區分村里總額 $\neq$ 每納稅單位平均所得 $\neq$ 個人所得分布）」、「抽樣／申報母體涵蓋偏差」、「跨年名目金額 vs. 實質購買力」**幫使用者的論點把關。
   - **單一故事線漏斗收斂（針對 Medium 每週一圖／輕量數據敘事專欄任務）**：**豁免**模式 1 的 Step 4 跨域類比與 Step 5 多分支零刪減擴張，最終收斂定案為：
     - **「1 個核心數據故事主軸 ＋ 1～2 張圖表的敘事分工（主色破題 $\rightarrow$ 次色深挖）＋ 專欄報導大綱（字數依使用者需求、去冗餘，含說明書第 6 章的解讀邊界與引導式思考方向）」**。
   - **逐輪更新與 Phase 2 骨架交接（佔位符硬閘門）**：迴路三每輪互動即時覆寫 `01_phase1_socratic_log.md` 第 2 節（切角挑選）與第 3 節（深挖與製圖 6 條件全預填拍板）；使用者確認收斂大綱後，覆寫第 5 節並將狀態改為 `已完成`（保持獨立自洽，不附掛 Phase 2 藍圖連結），隨即讀取 [`../shared/router.md`](../shared/router.md) 並**立即依 [`../shared/blueprint_template.md`](../shared/blueprint_template.md) 建立 `02_phase2_generation_blueprint.md` 骨架**（未明示拍板之主幹項填 `[待使用者明示拍板]`、選定分枝填 `[待確認分枝細節]`）。**即使格式已透過「智慧直通」鎖定（如 `D+B`），仍須完整列出全域三支柱所有選項並獲使用者明示拍板（嚴禁將確認大綱／無異議視為默許預設）；藍圖殘留任何佔位符前絕對禁止生成圖表或文章！**
