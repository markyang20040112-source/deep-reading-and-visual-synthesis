# Format B 輸出載體規格（A4 印刷級深度報告 `.md` + `.pdf`）

> **單一職責定位（Single Responsibility）**：本檔專責 **Format B 輸出至 A4 印刷級深度報告（`.md` + `.pdf`）之載體編排、注意力節律、內建 A4 直向輕量簡圖 API、Playwright/Chromium A4 印刷 CSS 規格與防斷框工程守則**，與具體寫作文體徹底解耦——**僅當 [`01_plan.md`](./01_plan.md) 選定 A4 PDF 載體時按需載入**，並須搭配藍圖中該篇各章節所選用之 `genres/*.md` 文體模組共同執行（Medium 純淨原生 `.md` 載體已獨立拆出至 [`02_build_medium.md`](./02_build_medium.md)，與本檔 100% 隔離）。
> - **分枝規劃、驗收與設計武器庫連動**：前置章節文體混搭與字體規劃見 [`01_plan.md`](./01_plan.md)；驗收見 [`03_qa.md`](./03_qa.md)；筆風 `Slot 1`、`Slot 3`、`Slot 4` & `Slot 8` 控制語氣與錨點（[`../../shared/visual_cognition_core.md`](../../shared/visual_cognition_core.md)），惟啟用 `genres/empirical_data.md` 之章節由該文體紀律優先把關；若主幹或本分枝開啟**重點標註版（原模式 2 `editorial_narrative`，用於獨立無正文輔助附頁圖表或編輯室社論組件）**，同步載入 **[`../../shared/editorial_narrative_spec.md`](../../shared/editorial_narrative_spec.md)**；若開啟**主題創意版（原模式 3 `bespoke_metaphor`）**主題裝幀則按需加載 **[`../../shared/creative_armory/INDEX.md`](../../shared/creative_armory/INDEX.md)**。
> - **動工前藍圖硬閘門**：撰寫報告或編譯 PDF 前必檢 `02_phase2_generation_blueprint.md`，只要仍殘留任何 `[待使用者明示拍板]` 或 `[待確認分枝細節]`，**嚴禁開工**！

---

## 一、 動態擴章、跨文體混搭與 PDF 內容承載原則（Zero-Truncation & Cross-Genre Integration）

- **理論依據**：**體裁分析理論（Genre Analysis, Swales 1990）** 與 **金字塔原理（Pyramid Principle, Minto 2009）**。
- **頁數無硬性上限、以去冗餘取代強制壓縮（Zero-Truncation Dynamic Chapters）**：
  - 報告總頁數與篇幅由內容深度、圖表數量、視覺留白以及使用者指定之字數下限／上限（若有）自然決定，**嚴禁設定任意固定頁數上限強行砍內容，亦嚴禁為湊頁數而灌水**。
  - 當 Phase 1 Step 5 收斂出多項核心論證與批判延伸分支時，**嚴禁刪減或合併壓縮批判議題**，應**動態擴充一級大章節（`壹、貳、參、肆、伍、陸、柒...`）** 並依 [`01_plan.md`](./01_plan.md) 藍圖為每章套用最合適的 `genres/*.md` 文體模組（如以 `narrative_reflection` 破題 $\rightarrow$ `empirical_data` 呈現統計實證 $\rightarrow$ `analytical_argument` 剖析機制 $\rightarrow$ `structured_blueprint` 收斂檢核矩陣 $\rightarrow$ `narrative_reflection` 引導式思考結尾）。
  - **跨文體銜接與文末「註」**：切進數據實證章節時收起誇飾修辭並嚴守分母／口徑／推論邊界；全文涉及多組統計口徑或調查限制時，將細節集中收斂於文末統一的「註」與官方來源，維持正文流暢度。
  - **正文數字精度與內嵌配圖邊界（`[004]`）**：依藍圖拍板之「正文數字精度」撰寫散文（學術／法律／稽核報告多採 **精確實數** 保留完整小數與檢定值；大眾深度報告則可選 **直覺約數**）。若章節內嵌 Format D 統計圖且正文已有完整導讀，配圖優先維持 **純淨標準版（`standard_rigorous`）**，避免海報式圖內敘述框與正文重複。

*(註：若本次選定之載體為 **Medium / 網頁純淨原生 Markdown**，請立即切換至獨立專檔 [`02_build_medium.md`](./02_build_medium.md)，免除編譯 PDF。)*

---

## 二、 注意力節律與雙模態混合排版法則（Attention Cadence & Dual-Modal Formatting）

### 1. 「注意力波峰與波谷」交錯節律（Attention Peak-and-Valley Cadence）
- **理論依據**：**雙碼理論（Dual-Coding Theory, Paivio 1986）** 與 **認知負荷理論（Sweller 2011）**。若整份報告全部堆滿卡片與表格，會引發「視覺網格疲勞（Grid Fatigue）」；若全部皆為純文字長段落，則缺乏結構錨點。
- **交錯結構**：當章節包含結構化視覺組件（尤其選用 [`structured_blueprint.md`](./genres/structured_blueprint.md) 時）應遵循 **「敘事波谷（Narrative Valley）$\rightarrow$ 結構波峰（Structural Peak）$\rightarrow$ 洞見收斂（Synthesis Takeaway）」** 節律：
  1. **章節前導與過渡敘事段落（Narrative Exposition Paragraphs）**：在進入高密度表格、架構圖或公式前，撰寫完整流暢的前導散文交代背景脈絡與問題意識（不切碎成零散單句，亦不堆砌重複廢話；若該章屬 `empirical_data` 則遵守路標首句 $\rightarrow$ 事實對比 $\rightarrow$ 煞車限定）。
  2. **高密度結構化視覺組件（Tables / Parallel Anatomy Matrices / Cards — 受筆風檔 `Slot 1` & `Slot 4` 控制）**：將多維度對比、階段指標或正反案例收斂為三線表（`<table>`）或雙欄卡片（`.card-grid-2`）。條目開頭錨點格式（`Anchor_Format`）依現行筆風檔 `Slot 4` 規範執行。
  3. **獨立公式展示塊（Display Equation Box — 受筆風檔 `Slot 4` 控制）**：凡涉及數學、統計或邏輯關係式，抽離為獨立置中的展示區塊，並在下方緊接公式導讀（逐項解釋符號意義與加權口徑）。

### 2. A4 直向原生輕量架構圖與格式解耦鐵律（Strict Format A Decoupling & A4-Portrait-Native Diagrams）
- **【嚴禁將高密度 Format A 知識圖譜嵌入 Format B PDF（亦禁用 A4 橫向 Format A 跨頁）】**：
  - Format A（`23.8" × 12.6"–15.4"` 全景知識圖譜 `.png`）與 Format B（A4 直向深度報告 `.pdf`）為**各自獨立交付**的載體。
  - **標準處置規範（Format B 自給自足，免勾選 Format A）**：
    1. **概念／架構流程圖改採「A4 直向原生輕量簡圖（`189mm` / `7.44"` 寬，`300 DPI`）」**：直接呼叫 [`../../scripts/generate_mindmap.py`](../../scripts/generate_mindmap.py) 內建之 **`setup_a4_portrait_canvas()` / `draw_a4_node_box()` / `draw_a4_arrow()` / `save_a4_portrait_figure()`**，僅呈現精簡關鍵詞節點＋有向箭頭＋短標籤（真實字級 `8.5–10.8pt`），**絕對禁止將長篇條列散文塞進報告圖框**。
    2. **所有高密度論證與對比細節留在原生 HTML 散文與三線表**。
    3. **量化實證圖表（Format D 單面板 `12.0"×6.4"` / `12.8"×6.7"`）可原生直向嵌入**：以 `<figure>` 搭配完整圖說（`figcaption`）並於前後正文互文導讀（嚴禁「只貼圖不解說」，亦嚴禁寫「從這張氣泡圖／蝴蝶圖可見…」這類無意義的圖表報幕語）。

### 3. A4 原生事件時間軸組件與情境選配守則（Format B Native Timelines）
當 A4 PDF 報告需要呈現跨期歷史脈絡、制度演進或作業流程時，一律調用 [`../../scripts/timeline_renderer.py`](../../scripts/timeline_renderer.py) 生成原生 HTML+SVG 組件（Print-CSS 已自動由 `pdf_report_engine.build_report_css()` 載入並含 `print-color-adjust: exact` 與 `clreq_kaiti` 首行免縮排保護），嚴禁硬塞橫向跨頁圖譜或圖片時間軸：
1. **主力版型 `B+`｜極性／雙陣營中心軸（`render_center_spine_timeline()`）**：
   - **結構底線**：中心時間軸向左右長出卡片（推薦依「有利 vs. 施壓」或「主方 vs. 對手／外部」極性分邊）；當單張卡片涵蓋多位行為者或多個時間節點時，**必須使用 `segments` 換行類列點**維持徽章左側對齊。
   - **三大情境選配層（按需開啟，不強制全開）**：
     - **選配 ① 雙側天平面積帶（`temp: {leftPct, rightPct, label}`）**：主題具明顯順逆風或勢力消長時開啟，直接將張力溫度計融入底層漸層面積帶，**不獨立另立硬性溫度計版型**。
     - **選配 ② 枝條語意分級（`weight="core"|"context"`）**：區分「核心轉折（粗實線＋核心徽章）」與「背景脈絡（虛線＋背景徽章）」。
     - **選配 ③ 中軸定向因果虛線（`causal: {dir: "left"|"right"|"both", label, color}`）**：於左右並存列（clash）中軸以 `←`／`→`／`↔` 虛線與短標籤直接指明因果推進方向。
2. **特化版型 `G`｜一頁蛇形 S 彎時間軸（`render_serpentine_timeline()`）**：
   - **嚴格適用邊界**：僅限**單一視角／單一主體之線性演進總覽**（如單一產品／技術世代迭代、標準作業流程 SOP、人物生平、單一法規沿革，$\le 12$ 步收斂於單頁 A4）；凡涉及多方角力或對立陣營之議題，**禁止選用 `G`**，改用 `B+`。
3. **導覽組件｜精簡橫向階段條（`render_horizontal_ribbon()`）**：
   - 用於章節開頭呈現 3～5 步宏觀階段概覽，精煉摘要即可，勿堆砌長文。

---

## 三、 黑盒引擎 API 簽名、Playwright/Chromium A4 印刷規格與自適應分頁守則

> [!IMPORTANT]
> **【底層引擎黑盒呼叫鐵律（Black-Box API Rule）】**：[`../../scripts/pdf_report_engine.py`](../../scripts/pdf_report_engine.py)、[`../../scripts/timeline_renderer.py`](../../scripts/timeline_renderer.py)、[`../../scripts/generate_mindmap.py`](../../scripts/generate_mindmap.py)（A4 簡圖 API）與 [`../../scripts/verify_visual_outputs.py`](../../scripts/verify_visual_outputs.py) 已封裝 A4 直向印刷 CSS、現代黑體與標楷體雙模主題、**通用 `<h2>` 殘餘空間自適應分頁**、**短／長表自動分流與輕量尾端保護**、**`B+`/`G`/階段條原生時間軸**及自動轉圖驗收。撰寫生成腳本時，**請直接依下方 API 簽名 `import` 呼叫，日常執行嚴禁呼叫 `view_file` / `read_file` 讀取 `scripts/*.py` 原始碼**（除非發生執行報錯需除錯）！

```python
# === scripts/pdf_report_engine.py, timeline_renderer.py, generate_mindmap (A4) & verify_visual_outputs.py Black-Box API ===
from pdf_report_engine import (
    load_document_theme,         # (doc_theme_id=None) -> Dict[str, str]
    build_report_css,            # (theme="modern_sans" | "clreq_kaiti", body_pt=10.9, doc_theme_id=None) -> str (auto-includes build_timeline_css)
    apply_content_adaptive_rules,# (body_html, short_table_max_rows=5) -> str (Tags table-short/table-long & light-tail callout)
    wrap_report_html,            # (title, body_html, theme="modern_sans", body_pt=10.9, extra_css="", doc_theme_id=None, adaptive_layout=True) -> str
    compile_html_to_pdf,         # (html_content_or_path, output_pdf_path, cleanup_temp_html=True, wait_ms=400) -> str
    compile_adaptive_report_pdf, # (title, body_html, output_pdf_path, theme="modern_sans", body_pt=10.9, extra_css="", doc_theme_id=None, genre=None, min_remaining_ratio=None, skip_first_h2=True, return_diagnostics=False) -> str | dict
)
from timeline_renderer import (
    DEFAULT_ACTORS,              # Topic-agnostic actor palette tokens: primary/secondary/positive/negative/teal/amber/neutral
    resolve_actor_tokens,        # (actor_key, actors_map=None) -> Dict[str, str]
    render_actor_badge,          # (actor_key, label=None, actors_map=None) -> str
    render_center_spine_timeline,# (items, legend_note=None, lane_headers=None, show_temp_legend=True, actors_map=None, spine_color="#1B365D", spine_dark="#0F2342") -> str [B+]
    render_serpentine_timeline,  # (items, title="單頁 S 型演進總覽", subtitle=None, row_size=4, actors_map=None, accent_color="#1B365D") -> str [G]
    render_horizontal_ribbon,    # (stages, actors_map=None) -> str (3-5 step stage ribbon)
    build_timeline_css,          # (theme_tokens=None) -> str (A4 Print-CSS with print-color-adjust: exact)
)
from generate_mindmap import (
    setup_a4_portrait_canvas,    # (height_in=2.30, dpi=300, theme="swiss_editorial") -> (fig, ax, theme_dict) [7.44" / 189mm]
    draw_a4_node_box,            # (ax, x, y, w, h, badge, title, lines=None, theme=None, accent_key="primary") -> (x, y, w, h)
    draw_a4_arrow,               # (ax, p0, p1, label=None, theme=None, accent_key="primary", rad=0.0, label_dy=8.5, font_pt=8.0) -> None
    save_a4_portrait_figure,     # (fig, output_path, theme=None, dpi=300) -> None
)
from verify_visual_outputs import (
    render_pdf_to_pngs,          # (pdf_path, out_dir=None, dpi=180) -> List[str] (Generates _preview_<stem>_p01.png, ...)
    cleanup_preview_artifacts,   # (target_dir) -> List[str] (Removes _preview_*.png, _tmp_*.html, test_*.png)
)
```

### 1. A4 邊距擴張與舒適字級規格（Expansive Print Margins & Comfortable Typography）
- **頁面尺寸、擴張印域與單行最佳行寬**：`@page { size: A4 portrait; margin: 11mm 10.5mm 12mm 10.5mm; }`（可列印寬度 **`189mm`**，正文單行最佳漢字寬度 **`38～44` 漢字**）。
- **舒適字級與行高硬指標**：
  - 報告主標題（`h1`）：**`20pt ~ 24pt Bold`**；章節與區塊標題（`h2`, `h3`）：**`12.0pt ~ 14.5pt Bold`**。
  - 正文段落（`p`）：**`10.8pt ~ 11.2pt`**（引擎預設 `10.9pt`），**行高 `1.68 ~ 1.75`**（預設 `1.70`），段距 `margin-bottom: ~8px`（`orphans: 3; widows: 3;`）。
  - 表格、卡片與收斂框（`table`, `td`, `.card-body`, `.callout`）：**`9.6pt ~ 10.0pt`**（引擎預設 `9.8pt`），**行高 `1.50 ~ 1.55`**（預設 `1.52–1.54`），舒適內距（`th, td { padding: 6px 8px; }`、`.card-body { padding: 8px 10px; }`、`.callout { padding: 8px 12px; }`）。
  - 圖說（`figcaption`）：**`9.0pt`**（行高 `1.45`）；表標題（`caption`）：`9.6pt Bold`。
- **傳統中文學術／課程報告排版模式（`theme="clreq_kaiti"`：W3C CLReq `DFKai-SB` 標楷體 ＋ 段落首行空兩格）**：
  - 傳入 `theme="clreq_kaiti"` 可將全篇字型設為 **`font-family: "DFKai-SB", "標楷體", "BiauKai", "Times New Roman", serif;`**，並自動為正文散文段落設定 **`p { text-indent: 2em; }`**（表格 `td`、卡片 `.card-body p`、`.callout p` 與圖說維持不縮排）。
- **PDF 報告與 PPTX 簡報「預設獨立原則」與「特例連動檢查」**：
  - **預設完全獨立**：嚴禁在 PDF 報告中自行生成「PPTX 簡報頁次配當表」或互相綁定頁數，除非使用者或課程規範特別要求。
  - **特例跨格式連動檢查**：唯有明確要求列出 PPTX 頁次配當時才生成，且修改簡報後必須同步更新報告內所有頁數與頁次數字。

### 2. 「通用內容自適應分頁」與「短／長表分流 ＋ 輕量尾端保護」鐵律
- **通用 `<h2>` 殘餘空間自適應分頁（Generic Content-Adaptive Smart Pagination）**：
  - 嚴禁對所有章節一律寫死 `break-before: page`，亦嚴禁在章節半途硬插 `.page-break` 切斷圖文呼應。
  - 直接呼叫 `pdf_report_engine.compile_adaptive_report_pdf()`，引擎自動實測每個 `<h2>` 在實際 PDF 頁面下方的剩餘空間比例（`rem_ratio`）：剩餘空間 $\ge$ `min_remaining_ratio` 時自然接續流動；$<$ `min_remaining_ratio` 時自動注入 `chapter-start` 換頁。
  - **PDF 分頁密度門檻參數（`genre` parameter — 控制 `min_remaining_ratio`，與文章內容文體模組解耦）**：結構化組件／矩陣偏多之章節版型（`genre="memo"` / `"blueprint"`）預設 **`0.34`**；連續散文敘事偏多之版型（`genre="synthesis"` / `"cards"`）預設 **`0.22`**（亦可用 `min_remaining_ratio` 顯式指定）。
- **內容自適應防斷頭／防孤尾與短／長表分流**：
  1. `h2, h3, h4, caption { break-after: avoid; }` ＋ `p { orphans: 3; widows: 3; }`。
  2. `apply_content_adaptive_rules()` 自動依表身資料列數（`<tbody> tr`）分流：**短表（`<= 5` 列）** `table-short`（`break-inside: avoid`）；**長表（`> 5` 列）** `table-long`（`break-inside: auto`、`tr { break-inside: avoid; }`、`thead { display: table-header-group; }`）。
  3. **彈性輕量尾端保護**：`.callout` 本身 `break-inside: avoid`，僅在緊接於輕量前導區塊後自動附加 `keep-with-prev`（`break-before: avoid`），絕不將大型 `<figure>` 或長表格硬綁進 `break-inside: avoid` 容器。
- **防溢位斷框**：所有結構容器均受 `break-inside: avoid` 保護；**嚴禁**設定固定 `height` 或 `overflow: hidden`，標題列圓角一律設於 `.card-header` 本身（`border-radius: 6px 6px 0 0;`）。

---

## 四、 重點標註版（原模式 2 `editorial_narrative`）Print-CSS 編輯室社論組件

當主幹或本分枝開啟 **重點標註版（原模式 2 `editorial_narrative`）**（或主題創意版併同選用編輯室社論排版）時，`scripts/pdf_report_engine.py` 內建以下 4 組經 Chromium A4 實測防斷框之編輯室社論組件可供選用（完整 HTML 範本見 [`../../shared/editorial_narrative_spec.md`](../../shared/editorial_narrative_spec.md) 第二節；請留意避免將組件標題與相鄰正文段落重複複誦，若章節屬 `empirical_data`，組件文案仍須遵守去誇飾鐵律）：
- **`.editorial-masthead`**（`.masthead-kicker`、`<h1>`、`.masthead-deck`）
- **`.big-stat-callout`**（`.big-stat-number`、`.big-stat-label`）
- **`.myth-reality-split`**（`.myth-box` 左紅 vs. `.reality-box` 右綠）
- **`.methodology-traffic-light`**（`.traffic-tier` 及 `.traffic-badge-green` / `.traffic-badge-yellow` / `.traffic-badge-red`）

*(編譯完成後立即依 **[`03_qa.md`](./03_qa.md)** 執行雙軸驗收與暫存檔清理。)*
