# Format E 網頁端建構規格（HTML 互動儀表板、CIELAB 鎖色、活連 Sheets 與雲端部署）

> **單一職責定位**：專責 **Format E 互動式 Web 數據儀表板（`.html`/`.css`/`.js` ＋ 選配 `24" × 14"` 靜態全景圖 `.png`）** 的建構工程與雲端部署。僅當 `02e_dashboard_spec.md` 通過 `--verify-dashboard-spec` 驗核且選定產出網頁端時載入（只做 Looker Studio 時 **0 讀取**，改讀 [`02_build_bi_studio.md`](./02_build_bi_studio.md)）。
> - **開工硬閘門**：確認藍圖 `## 0` 無 **`[待使用者明示拍板]`** 且 `## Format E` 無 **`[待確認分枝細節]`** 前，嚴禁動工！
> - **SSOT 連動**：內部圖表選型與編碼誠實三鐵律依 [`../format_d_charts/01_plan.md`](../format_d_charts/01_plan.md)、[`../format_d_charts/02_build_core.md`](../format_d_charts/02_build_core.md) 與對應 `families/*.md`；微文案受 `Slot 6 & 8` 控制（[`../../shared/visual_cognition_core.md`](../../shared/visual_cognition_core.md)）。專版按需加讀 [`../../shared/editorial_narrative_spec.md`](../../shared/editorial_narrative_spec.md) 或 [`../../shared/creative_armory/INDEX.md`](../../shared/creative_armory/INDEX.md)。

---

## 一、 動態版型與實證空間密度標準（Zero Hardcoded Layouts）

1. **嚴禁寫死圖表與頁籤**：圖表類型、分區數與互動行為 **100% 依 `02e_dashboard_spec.md` 實作**，嚴禁任何資料都機械套固定四圖。
2. **釐清 `75-20-5` 色彩比 vs. 實證結構留白（`T19`）**：
   - **`75-20-5` 是色彩柔和比例**（75% 淺色畫布與深灰字舞台、20% 語義色、5% 焦點色），**絕不是畫面 75% 空白！**
   - 依 Stephen Few (2006)、Tullis (1983, 1997) 與 Bach et al. (2022, IEEE VIS 144 份儀表板實證)：**內容卡片區佔 `70%～80%`**、**結構留白（外邊距＋卡片間距 `gap 16~24px`＋內距 `padding 16~24px`）佔 `20%～30%`**；頂排 KPI 卡嚴控 **`3～4` 張**（手機 `2×2`），以細框與留白取代厚重陰影與粗黑線。
3. **無障礙與雙視口響應式**：
   - 若規格書為雙裝置模式，`<= 860px` 雙欄改單欄、`<= 520px`（基準 `390px`）KPI 改 `2×2`、控制列折行、長文字膠囊允許換行（`white-space: normal; max-width: 100%;`）、窄段百分比於行動版隱藏並保留點擊 Tooltip。
   - **SVG 排版紀律**：零旋轉中文 Y 軸標題（改置左上水平單位標籤）；數值貼近短長條或菱形／圓點標記時，優先內嵌高對比深字於寬長條內，或將標記與數值合併標於外側，嚴防 `<text>` 壓住標記。

---

## 二、 黑盒引擎 API 簽名（嚴禁讀 `scripts/` 原始碼，除錯除外）

```javascript
// === js/gephi_palette.js (由 hcl_color_engine.export_gephi_palette_js 匯出) ===
const {
  PALETTE,                      // { categories, badgeTints, other:'#CBD5E1', na:'#D9D9D9', divergingCenter:'#F5F6F7', seqOrange, seqBlue, seqPink, seqGreen, divergingHex, entityColors, entityAliases }
  getSequentialColor,           // (val, min, max, scale='orange', discreteSteps=false) -> '#RRGGBB'
  getDivergingColor,            // (val, center=0, maxSpan=1, discreteSteps=false) -> '#RRGGBB'
  getEntityColor,               // (name, fallback=null) -> '#RRGGBB' | null (連動 02_color_registry.json)
  bindQualitativeColors,        // (categories, allowTop4Aggregation=true, otherLabel='其他項目合計') -> { colorMap, badgeTintMap, ... }
  getCategoryBadgeTint,         // (catOrKey, badgeTintMap) -> 0.00 極淺底色 hex（禁 rgba）
  deriveThematicPalette,        // (themePresetOrHex, { activate: false }) -> customPaletteObj
} = window.GephiPalette;
```
```python
# === scripts/dashboard_engine.py & scripts/verify_visual_outputs.py ===
from dashboard_engine import (
    audit_data_contract,            # (contract) -> dict (擋不可加總人數與非對稱漏斗)
    generate_constrained_demo_data, # (contract, out_dir, prefix='demo', seed=42, days=30) -> dict
    swap_real_data,                 # (csv_path, contract, out_dir, dataset_key) -> dict
    build_google_sheets_config,     # (spreadsheet_id, tabs, ga4_measurement_id='', out_js_path=None) -> dict
)
from verify_visual_outputs import (
    verify_dashboard_spec,          # (spec_md_path) -> dict (CLI: --verify-dashboard-spec)
    verify_dashboard_bundle,        # (dashboard_dir, spec_md_path=None, data_mode='auto') -> dict (CLI: --verify-dashboard)
)
```

---

## 三、 色彩工程、防誤導資料契約與標準 CSS 骨架

1. **`:root` 集中變數 ＋ 跨視角鎖色**：`css/style.css` 須與 `PALETTE.categories` / `PALETTE.badgeTints` 同步；篩選、排序或切頁籤時**必須查全域 `categoryColorMap` 或 `getEntityColor(name)`，嚴禁依當前畫面 `idx` 重排換色**。
2. **零 Alpha 徽章底色鐵律**：**嚴禁對 `.delta-pill`、`.badge`、`.tag` 使用 `rgba(...)` 或 `${hex}20` 當背景色**，一律使用循序色階 `0.00` 極淺純色節點（`getCategoryBadgeTint()`）。
3. **純明細正規化與 `df_other` 消歧**：連續循序圖須先剔除 `df_subtotal`，傳入純明細 `df_detail` 真實 `vMin/vMax`；`>4` 類別預設「4+1 聚焦」，嚴禁把 `df_other` 混入彩色主色柱或以 5 階循序色階模除塗抹無序類別。
4. **等寬數字與三層表面**：所有 `.kpi-value`、`.delta-pill`、`td.num` 與座標軸強制 `font-variant-numeric: tabular-nums;`。基準骨架：
   ```css
   :root {
     --color-cat-1: <cat1>; --tint-cat-1: <tint1>; --color-cat-2: <cat2>; --tint-cat-2: <tint2>;
     --color-cat-3: <cat3>; --tint-cat-3: <tint3>; --color-cat-4: <cat4>; --tint-cat-4: <tint4>;
     --color-other: #CBD5E1; --color-na: #D9D9D9; --div-zero: #F5F6F7;
   }
   body { background: #F8FAFC; color: #0F172A; font-family: "Noto Sans TC", "Microsoft JhengHei", system-ui, sans-serif; line-height: 1.55; }
   .chart-card { background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; padding: 20px 24px; box-shadow: 0 1px 3px rgba(15,23,42,0.04); }
   .kpi-value, .delta-pill, td.num, th.num { font-variant-numeric: tabular-nums; font-feature-settings: "tnum"; }
   .delta-pill { display: inline-flex; align-items: center; padding: 2px 9px; border-radius: 999px; max-width: 100%; white-space: normal; }
   ```
5. **互動回饋與靜態全景圖**：每個元件外框須標記 **`data-component-id="<ID>"`**（與規格書 1:1 閉環）；自訂 Tooltip 含單位與佔比；若採雙模態交付（含靜態全景圖），以 `matplotlib` `GridSpec`（`24" × 14"`, `dpi=300`）輸出，嚴禁 Emoji 並呼 `check_matplotlib_text_collisions(fig)`。

---

## 四、 兩種資料連線模式（嚴格二擇一，禁混用偷換！）

| 模式 | 適用情境 | 實作鐵律 |
| :--- | :--- | :--- |
| **模式 1｜`google_sheets_live`**<br>*(作者預設)* | 試算表更新、網頁重整即同步 | 以 `build_google_sheets_config()` 產 `./js/config.js`（`gviz/tq?tqx=out:csv&sheet=<tab>`，`cache: "no-store"`），支援 `?test_broken_sheet=1` 供 QA 測斷線。<br>**【零舊備胎鐵律】嚴禁同時打包 `data/*_data.js` 或 `*_data.json`！** 任一分頁失敗立即隱藏圖表、顯示 `role="alert"` 警示框與重試鈕，絕不拿過期舊數字誤導讀者。 |
| **模式 2｜`offline_bundled`** | 固定歷史快照、機密本機雙擊離線開 | 同時輸出 `data/<name>_data.js`（`window.DASHBOARD_DATA` 防 `file://` CORS）與 `*_data.json`。若無實檔而由 `generate_constrained_demo_data()` 產生示範資料，畫面必須醒目顯示「**練習用示範模擬資料（非真實觀測值）**」橫幅；拿到實檔後以 `swap_real_data()` 抽換。 |

---

## 五、 選配 GA4 追蹤模組 ＋ 自包含檔案結構

```text
<dashboard_dir>/
├── index.html          # 純 ./ 相對路徑、零 cdn.tailwindcss.com、標註 data-component-id
├── css/style.css       # 自包含 CSS（零外部框架依賴）
├── js/
│   ├── gephi_palette.js
│   ├── config.js       # Sheets 網址或模式設定 + 選配 GA4_MEASUREMENT_ID: ""
│   ├── analytics.js    # 僅在 GA4_MEASUREMENT_ID 符合 /^G-[A-Z0-9]+$/i 時載入 gtag.js
│   └── dashboard.js    # RFC-4180 CSV 解析、A1~Dn 繪圖與互動反應矩陣
├── data/               # 僅 offline_bundled 模式存在；google_sheets_live 模式嚴禁存在！
├── .nojekyll
├── .gitignore          # 排除 .DS_Store, Thumbs.db, .netlify/, .wrangler/, node_modules/
└── README.md           # 專案說明、本機預覽、部署指令與 4 步 GA4 啟用教學
```
- **選配 GA4 `js/analytics.js`**：`GA4_MEASUREMENT_ID` 留空時**完全不發出任何網路請求**（零錯誤）；填入 `G-XXXXXXXXXX` 後動態載入 `gtag.js` 並送出篩選、指標切換、點擊與重設自訂事件（查看數據直接使用原生 Google Analytics 4 後台）。

---

## 六、 雲端直推部署閉環（單一平台擇一，嚴禁目錄內 `git init`）

通過 [`03_qa.md`](./03_qa.md) 驗收後，依 `config/user_preferences.json` 之 `web_deploy.provider` 執行部署（**公開部署前必提醒訪客可檢視網頁內所有連線網址與資料**）：

| 平台 | 標準部署方式（一次只推選定平台） |
| :--- | :--- |
| **`github_pages`**<br>*(作者預設)* | **方式 A（獨立公開倉庫 — 推薦）**：將乾淨前端檔（不含私人筆記與 `test-*.json`）複製到系統暫存資料夾，於暫存區 `git init -b main` ➔ `gh repo create <user>/<repo> --public` ➔ `git push` ➔ `gh api -X POST repos/<user>/<repo>/pages -f source[branch]=main -f source[path]=/`。**嚴禁在原儀表板子目錄內 `git init`！**<br>**方式 B（外層主倉 subtree 備援）**：`git subtree split --prefix="<路徑>" -b deploy` ➔ `git push <repo> deploy:main --force` ➔ `git branch -D deploy`。 |
| **`netlify`** | `npx netlify-cli sites:create --name "<site>"` ➔ `npx netlify-cli deploy --dir "<目錄>" --prod --site "<site>"`（建議先不加 `--prod` 跑預覽；有對應外掛且已登入時可優先用外掛）。 |
| **`cloudflare_pages`** | `npx wrangler pages project create "<proj>" --production-branch main` ➔ `npx wrangler pages deploy "<目錄>" --project-name "<proj>" --branch main`。 |
| **`none`** | 僅保留本機 Deploy-Ready 封裝，不上傳網路。 |

- **藍圖鎖定**：部署完畢必須將 `provider`、倉庫／站點名、正式網址、Google Sheet 連結、選配 GA4 ID 與部署日期寫回 `02_phase2_generation_blueprint.md` 之 **`## Format E 分枝藍圖`**；日後更新一律沿用原站點重推，嚴禁另開重複站點。
