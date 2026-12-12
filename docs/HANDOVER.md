# 交接（OLE-QS 題庫）

> 本文件供接手的 Agent 對照程式碼與專案現況使用。代碼定義見 `CLAUDE.md`「Agent 交接協定」；題目層級的問題清單與指令另放 `docs/agent/*.json`（代碼表 `docs/agent/CODEBOOK.json`）。

## LOG

> 最新在最前，一筆一行。代號：M 題庫維護（本 repo）、P 高中原創產題、J 國中補題、L 標註（題型／單元／版本）。

```json
[
{"t":"2026-12-12T16:10:00+08:00","a":"M","c":"749ece38","i":[["W","web/public/index.html","題庫前端改 Self-learning 視覺"],["W","scripts/original_upload.py","r5 原創 220019 題上傳中，狀態 needs_review＋flag 待審題 #1"],["D","docs/agent/J1.json","國中補題 553 單元、需補 21423 題，目標每單元 50 題"],["D","data/curriculum/senior_english.yaml","高中英文單元表草稿 37 單元，未併入 senior.yaml"],["T","data/curriculum/senior_english.yaml","補各版本課次對照後併入 #2"],["T","-","社會康軒／南一先做跨版本單元對應再出題 #3"],["X","docs/agent/CODEBOOK.json","J1 回交 J1_ret.json，格式見 ret_gen"]]},
{"t":"2026-12-10T12:00:00+08:00","a":"M","c":"-","i":[["D","docs/agent/R5.json","第五輪原創題問題清單 4011 筆"],["D","data/curriculum/junior_patterns","階段 2 題型目錄寫回：地科 生物 歷史 地理 212 單元"],["W","-","P4 理化 公民 國文 英語 標註進行中"],["T","docs/ENGLISH_PUBLISHER_UNRESOLVED.csv","英語 42 份卷版本未決"]]}
]
```
