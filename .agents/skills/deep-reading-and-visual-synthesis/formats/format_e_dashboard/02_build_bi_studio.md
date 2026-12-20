# Format E Looker Studio (Data Studio) 建置規格

> **單一職責定位**：專責 **Google Looker Studio（原 Data Studio）免寫碼雲端報表** 的建置對映，僅當 `02e_dashboard_spec.md` 指定產出 Looker Studio 報表時按需載入（純做 HTML 互動網頁時 **0 讀取**，改讀 [`02_build_web.md`](./02_build_web.md)）。
> - **開工硬閘門**：確認藍圖 `## 0` 無 **`[待使用者明示拍板]`** 且 `## Format E` 無 **`[待確認分枝細節]`** 前，嚴禁動工！

---

## 一、 自動將互動矩陣轉譯為 Data Studio 設定清單

從 `02e_dashboard_spec.md` 第 6 節互動反應矩陣整理成 JSON 後，直接黑盒呼叫 [`../../scripts/dashboard_engine.py`](../../scripts/dashboard_engine.py)：
```bash
py .agents/skills/deep-reading-and-visual-synthesis/scripts/dashboard_engine.py export-looker --matrix "<matrix.json>" --out-md "<out_dir>/looker_studio_guide.md"
```
引擎會自動將每個控制項分類為 **頁面層級篩選器** vs. **群組層級篩選器** vs. **選用指標**，免手動猜測框選範圍。

---

## 二、 Google Sheets 長表預計算策略（彌補 BI 公式極限）

Looker Studio 內建計算欄位不易處理複雜統計（如 STL 季節分解、Type-7 IQR、加權全國平均與跨群體上漲占比）：
1. 先於本機以 Python / R 將高階指標與基準值算成**固定欄位（Precomputed Columns）**寫入 Google Sheets（與明細列同表或另建彙整分頁）。
2. Data Studio 直接連線該 Google Sheets（即時同步：試算表改數字、報表重整即更新），免除現場重算誤差。
3. 確認數字欄位型態（百分比、貨幣、日期）於資料源設定正確，並注意 `df_detail` / `df_subtotal` 篩選條件避免重複計算。

---

## 三、 篩選器雙層作用域 ＋ 原生選用指標

| 互動矩陣語義 | Looker Studio 正確設定方式 | 常見錯誤防呆 |
| :--- | :--- | :--- |
| **影響全部元件（`Filter` 全列）** | 設為 **頁面層級篩選器（Page-Level Control）**（例如：觀察月份、報表日期範圍）。 | 誤設成報表層級導致多頁分頁互相干擾。 |
| **只影響部分元件、基準卡須保持 `Unchanged`** | 將「篩選控制項＋目標 KPI／圖表」**全選按 `Ctrl+G` 組成群組（Group-Level Control）**；全國基準卡、上漲占比、IQR 與對照排行圖一律留在**群組外**。 | 忘記分群，導致一選單一縣市或單一品項就把全體基準與排行榜洗到只剩 1 條！ |
| **單一圖表切換指標（如年增率／月增率）** | 於圖表屬性啟用 **「選用指標（Optional Metrics）」**，將替代指標加入清單供讀者於圖表右上角一鍵切換。 | 為每個指標硬複製好幾張重複圖表塞滿畫面。 |

*(備註：Looker Studio 對純 `Highlight` 留灰對照支援有限，實作時優先以「常駐未篩選對照圖」或原生「交叉篩選」取代並在操作說明註明。)*

---

## 四、 GA4 活連線報表必檢清單

若資料源為 GA4 即時資源（例如 `usr-pwa`）：
1. **核對資源與時區**：確認 Measurement ID（避免誤連舊資源）與報表時區（台灣 `GMT+08:00`）。
2. **區分人數與次數**：問「多少人」用 **使用者總數**（去重估計值，禁跨頁相加），問「操作幾次」用 **事件計數**。
3. **自訂維度延遲與不回補**：新增之事件範圍自訂維度通常需 **24～48 小時** 生效且**不回補歷史資料**，報表標題或頁尾須標記生效切點。
4. **口徑與限制揭露**：頁尾附註日期範圍、Cookie／廣告阻擋低估、點擊導流 ≠ 外部完成，以及 App 安裝漏斗須依平台與方式分層（禁全平台 `app_installed ÷ app_install_click`）。
