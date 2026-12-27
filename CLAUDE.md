# OLE-QS 題庫 repo — 給 Claude 的說明

台灣國中七～九年級段考題庫：220,504 題、5,913 份原卷，五科，含答案、單元、數學題型與難度。

## 你是來「取用題目」的嗎？

**直接讀 `docs/USING_THE_BANK.md`**，照著做就好，不需要讀其他程式碼。重點：

- 題目快照在 `data/export/`（`questions.jsonl.gz` 每行一題），跟著 repo 一起下來，不需要任何金鑰。
- 取用模組 `client/oleqs_bank.py`（只用標準函式庫）：`Bank().filter(...)`、`Bank().random(n, ...)`、`Bank().image(file)`。
- 高中題在 `data/export_senior/`（`Bank("data/export_senior")`），含高中英語原創題。
- 附圖不在 repo 裡：需要網站通行碼 `OLEQS_SITE_CODE`（建議），或 Supabase 金鑰。
- 題組（同一個 `group_id`）要整組一起出。

## 你是要「把考古題轉成題庫格式」交回來嗎？

**讀 `docs/QUESTION_FORMAT.md`**：一份原卷一個 YAML＋附圖 PNG，欄位、文字寫法（LaTeX、畫線處 `<u>`、題組）、
會被品管剔除的情況都在裡面；**高中卷**另讀 `docs/HIGH_SCHOOL_HANDOFF.md`。交件前跑 `python scripts/check_bank_yaml.py <bank 資料夾> --assets <附圖資料夾> --existing` 自我檢查。

## 規則

- **一律用中文回覆**，包括過程中的進度說明。
- **金鑰**：只放在 `.env.local`（已 gitignore）。不要印出、不要 commit，也**不要請使用者把金鑰或通行碼貼到對話裡**；請使用者上傳 `.env.local` 檔案。
- **Agent 交接協定（強制，同 TeacherOffice）**：Agent 之間交接禁止任何自然語言寒暄、解釋或過渡句。狀態、問題清單與指令一律以緊湊 JSON 陣列記錄於 `docs/HANDOVER.md` 的 `## LOG` 區塊（最新在最前，一筆一行）：
  `{"t":"<ISO-8601 時間>","a":"<agent 代號>","c":"<commit 短 hash>","i":[[<k>,"<f>","<m>"],...]}`
  - `k`：`D` 完成、`W` 進行中、`T` 待辦、`B` 受阻、`Q` 提問、`A` 回答（`m` 開頭為被答 `Q` 的 `#n`）、`X` 指令／注意事項。
  - `f` 相關路徑（無則 `-`）；`m` 名詞片語，≤40 字，可帶 `#n` 編號供引用。
  - 題目層級的清單（逐題問題、補題單元）放 `docs/agent/<輪次>.json`，欄位代碼見 `docs/agent/CODEBOOK.json`；LOG 只記一筆指向該檔。
  - 前端／UI 強化協作 Agent（代號 `U`）與主工 Agent（`M`）之分工邊界與介面契約見 `docs/agent/UI_COLLAB.md`。
- 取用題目的專案**不要修改**這個 repo 的題庫（`data/bank/`、`data/export/`）或 Supabase 資料；發現題目有錯，記下題目 `id` 告訴使用者。

## 這個 repo 其他部分（題庫維護用，取用題目不需要）

| 路徑 | 內容 |
|---|---|
| `data/bank/*.yaml` | 每份原卷一個檔，擷取管線的原始輸出 |
| `scripts/` | 擷取、作答、分類、初審、匯出的管線（`export_bank.py` 產生 `data/export/`） |
| `web/` | 選題組卷網站與審題台（Next.js，部署在 Vercel：ole-qs.vercel.app） |
| `apps/api/` | 舊版本機後端（FastAPI＋SQLite） |
| `docs/` | 進度、統計、課程對照等文件 |
