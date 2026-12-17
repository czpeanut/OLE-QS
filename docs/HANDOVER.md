# 交接（OLE-QS 題庫）

> 本文件供接手的 Agent 對照程式碼與專案現況使用。代碼定義見 `CLAUDE.md`「Agent 交接協定」；題目層級的問題清單與指令另放 `docs/agent/*.json`（代碼表 `docs/agent/CODEBOOK.json`）。

## LOG

> 最新在最前，一筆一行。代號：M 題庫維護（本 repo）、P 高中原創產題、J 國中補題、L 標註（題型／單元／版本）、U 前端／UI 強化（契約見 `docs/agent/UI_COLLAB.md`）。

```json
[
{"t":"2026-12-17T14:00:00+08:00","a":"M","c":"-","i":[["A","docs/agent/COPYRIGHT_AUDIT.json","#U-12-17 已辦：1798 題 status rejected＋flag 版權疑慮"],["D","web/lib/data/counts.json","科目題數已扣 數學691 社會557 自然329 英語143 國文78"],["D","scripts/apply_copyright_block.py","下架腳本，回復檔 out/copyright_rollback_*"],["X","web/lib/questions.ts","U 勿再改 web/lib、client；DB 已下架，前端過濾留作備援"],["X","web/lib/data/counts.json","56 題所屬單元原本不在 counts，未扣"]]}
{"t":"2026-12-17T12:28:00+08:00","a":"U","c":"-","i":[["D","docs/agent/COPYRIGHT_AUDIT.json","徹查課本/習作/出版社直接抽題共1798題(含同題組)"],["D","web/lib/data/copyright_blocked.json","網站與取用模組即時停用1798題(含4-3課本P195數養廣角鏡)"],["D","client/oleqs_bank.py","Bank.filter() 即時排除 copyright_blocked.json"],["X","docs/agent/COPYRIGHT_AUDIT.json","請主工M於Supabase將清單內ID標為rejected並重算counts"]]},
{"t":"2026-12-16T16:30:00+08:00","a":"M","c":"-","i":[["D","data/curriculum/junior_patterns/國文","P4 國文 86 單元 599 題型；題型 tag 30218 向度 33833 難度補 836"],["D","data/curriculum/junior_patterns/英語","P4 英語 173 單元 980 題型；題型 tag 34855 向度 36403 難度補 3519"],["D","web/lib/data/patterns.json","題型清單重建 2137 鍵，他科題數保留"],["X","scripts/apply_p2_labels.py","flag 寫回只換 難度未校準，不刪其他旗標"],["T","-","P4 null 題 國文 3615 英語 1548 多為缺圖或題組缺文"]]},
{"t":"2026-12-15T10:00:00+08:00","a":"M","c":"-","i":[["D","/tmp/claude-0/r5_slice.sh","r5 原創九科全上線：地理23985 公民25354 國文15531"],["D","scripts/fill_sort_keys.py","高中與原創 362722 題補 sort_key：題型分段、單元內單選→多選、易→難"],["D","web/lib/render.ts","計算／問答作答區改留白不畫線"],["X","web/public/index.html","#s-lines 標籤改「計算／問答留白行數」，DOM ID 不變 #8"],["D","scripts/senior_upload.py","上傳改 upsert 不刪題、OLEQS_DOC_SLICE 分批可續傳"],["B","docs/agent/F1.json","58 題附圖待重裁：缺 18 份原卷（含向上114 五科）"],["T","docs/agent/R3V.json","高中數學重繪 72 張退件待重繪"],["X","web/lib/taxonomy.ts","patternName 補 subject/sub 參數，修 U 呼叫端型別錯 #9"]]},
{"t":"2026-12-13T15:05:00+08:00","a":"U","c":"-","i":[["D","docs/agent/UI_COLLAB.md","建立 Agent U 與 M 分工邊界及 UI 動畫元件契約"],["D","CLAUDE.md","交接協定登記協作 Agent U 與 UI_COLLAB.md"],["D","web/public/index.html","補齊頂部載入條/骨架/預覽遮罩/按鈕忙碌與轉場動畫"],["D","web/public/login.html","新增登入送出掃描線與按鈕驗證旋轉動畫"],["D","web/lib/data/patterns.json","對齊 M 的 子科目_版本_年級-學期_代號 鍵，補齊高中與國中缺漏草稿"]]},
{"t":"2026-12-13T14:20:00+08:00","a":"M","c":"-","i":[["D","out/figure_audit/fix_plan.json","附圖全庫 63551 張掃描完：空白／碎片撤圖 4、誤掛選項改回題幹 10、壞圖題目收回 58"],["T","docs/agent/F1.json","58 題重裁或補圖後恢復 #7"],["X","out/figure_audit/fix_rollback_20261213_061248.json","附圖修正回滾檔"],["D","scripts/original_upload.py","卷號改穩定雜湊，重跑不再產生重複卷"],["W","/tmp/claude-0/r5_driver.sh","地科殘留重複卷清理後重傳"]]},
{"t":"2026-12-13T09:10:00+08:00","a":"M","c":"-","i":[["D","out/redraw_r3/result.json","高中數學向量重繪第2-11批 1433 張並排審：1361 張上線取代原裁切圖"],["D","docs/agent/R3V.json","72 張重繪錯誤保留原圖 #6"],["T","docs/agent/R3V.json","重繪 agent 修正 F01 後重交"],["X","out/redraw_r3/rollback_old_figures.tar","原圖備份，回滾用"]]},
{"t":"2026-12-13T08:30:00+08:00","a":"M","c":"1131fc88","i":[["D","data/curriculum/junior_patterns","題型目錄寫回：理化66 公民77 國文16 英語31 單元"],["D","web/lib/taxonomy.ts","網站國中自然社會國文英語可依題型篩選"],["X","scripts/apply_p2_labels.py","題型 tag 鍵改為 子科目_版本_年級-學期_代號，已改 88527 筆"],["W","/tmp/claude-0/r5_driver.sh","原創 r5 依科目上傳中，數學完成"],["W","scripts/figure_audit.py","附圖 63551 張掃描中 #4"],["T","-","P4 國文 70 單元、英語 142 單元待交"],["T","-","理化公民題型偏粗，大題型再細分 #5"]]},
{"t":"2026-12-12T16:10:00+08:00","a":"M","c":"749ece38","i":[["W","web/public/index.html","題庫前端改 Self-learning 視覺"],["W","scripts/original_upload.py","r5 原創 220019 題上傳中，狀態 needs_review＋flag 待審題 #1"],["D","docs/agent/J1.json","國中補題 553 單元、需補 21423 題，目標每單元 50 題"],["D","data/curriculum/senior_english.yaml","高中英文單元表草稿 37 單元，未併入 senior.yaml"],["T","data/curriculum/senior_english.yaml","補各版本課次對照後併入 #2"],["T","-","社會康軒／南一先做跨版本單元對應再出題 #3"],["X","docs/agent/CODEBOOK.json","J1 回交 J1_ret.json，格式見 ret_gen"]]},
{"t":"2026-12-10T12:00:00+08:00","a":"M","c":"-","i":[["D","docs/agent/R5.json","第五輪原創題問題清單 4011 筆"],["D","data/curriculum/junior_patterns","階段 2 題型目錄寫回：地科 生物 歷史 地理 212 單元"],["W","-","P4 理化 公民 國文 英語 標註進行中"],["T","docs/ENGLISH_PUBLISHER_UNRESOLVED.csv","英語 42 份卷版本未決"]]}
]
```
