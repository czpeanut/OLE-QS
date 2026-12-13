# 協作 Agent 機制：前端／UI 強化（Agent `U` ↔ 主工 Agent `M`）

本文件定義「前端／UI 強化協作 Agent（代號 `U`）」與「主工 Agent（代號 `M`）」的分工邊界、共享介面契約與交接流程，確保雙方平行或接力開發時互不覆蓋、可即時掌握彼此異動。

---

## 1. 角色與檔案邊界

| Agent | 代號 | 負責範圍 | 禁止碰觸 |
| :--- | :---: | :--- | :--- |
| **主工 Agent** | `M` | `data/`、`scripts/`、`web/lib/`、`web/app/api/`、資料庫與題庫管線 | 非必要不覆寫 `web/public/*.html` 內既有的動畫 CSS/JS helper |
| **前端／UI Agent** | `U` | `web/public/index.html`、`web/public/login.html` 之視覺、動畫、載入狀態與互動回饋 | 不修改 `data/`、`scripts/`、`web/lib/data/*.json` 或 API 回傳格式 |

---

## 2. 交接與同步機制

1. **單一事實來源（`docs/HANDOVER.md`）**：
   - 任何一方完成一輪修改後，必須於 `docs/HANDOVER.md` 的 `## LOG` 陣列最前方新增一筆紀錄，標註對應 `a`（`"U"` 或 `"M"`）。
   - `U` 修改了 DOM ID、CSS class 或共用 JS helper 時，須同步更新本文件第 3 節「介面契約」，讓 `M` 在調整 API 或前端模板時可直接沿用。
2. **向後相容原則**：
   - 所有新增動畫與載入狀態皆採漸進增強（保留既有 DOM ID 與事件流），並完整支援 `@media (prefers-reduced-motion: reduce)`。

---

## 3. UI 動畫與載入元件契約（由 `U` 維護）

### 3.1 `web/public/index.html`
- **全域頂部進度條**：`<div id="top-progress" class="top-progress" aria-hidden="true"></div>`
  - JS helper：`setTopLoad(delta)`（計數器式 `pendingApi += delta`，於 `api()` 自動包覆呼叫，多併發請求不閃爍）。
- **按鈕非同步忙碌狀態**：
  - CSS class：`.btn.is-busy`（內建旋轉指示器 + 禁用點擊）。
  - JS helper：`withBusy(btn, busyText, fn)`，用於 `另存 PDF`、`存成我的試卷`、`重新整理`、`載入編輯`、`刪除` 等非同步操作。
- **各區塊載入骨架／遮罩**：
  - `#units` 載入中：`.unit-skel`（`loadUnits()` 自動渲染）。
  - `#list` 載入中：`.skel` HUD 掃描閃爍（`search()` 自動渲染）。
  - `#rand` 隨機挑題中：`#r-preview` 顯示 `.skel-mini` + `#r-go` / `#r-again` 進入 `.is-busy`。
  - `#pv` 組卷預覽中：`.pv-wrap` 內含 `#pv-load.pv-loading` 遮罩與旋轉環（`doPreview()` 自動切換 `.on`）。
  - `#papers` 我的試卷載入中：`.paper-skel` 表格骨架列（`loadPapers()` 自動渲染）。
- **操作與轉場動畫**：
  - 分頁切換：`section.on` 搭配 `tabIn` 進場動畫與 `.tab-ink` 滑動底線。
  - 彈窗／抽屜開關：`closeAnim(el, cls, done)` 統一處理退場動畫再設 `hidden = true`。
  - 題籃列／試卷項目異動：`.di.removing`、`.it.removing`（退場縮合）、`.it.flash`（上移／下移高亮閃爍）。
  - 圖片載入：`img` 預設淡入，完成後加上 `.loaded`（不影響既有 `sizeOpts` 比例計算）。

### 3.2 `web/public/login.html`
- 表單送出時按鈕切換為 `.is-busy` 並顯示「驗證中…」，搭配頂部 HUD 掃描線提示等待。
