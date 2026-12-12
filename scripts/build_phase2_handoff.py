#!/usr/bin/env python3
"""階段 2 作業包：非數學科題型目錄＋題型回標＋難度（試跑）、跨冊前置關係。 → handoff/P2_pilot/、handoff/P3_prereq/"""
import collections, gzip, json, shutil
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OUT = R / "handoff"
Q = [json.loads(l) for l in gzip.open(R / "data/export/questions.jsonl.gz", "rt", encoding="utf-8")]
Q = [q for q in Q if q["status"] != "rejected" and q["unit"] and q["subject"] != "數學"]
cur = json.load(open(R / "data/export/taxonomy/curriculum.json", encoding="utf-8"))
w = lambda p, rows: p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
grp = lambda q: "英語" if q["subject"] == "英語" else (q["sub_subject"] or q["subject"])
uid = lambda q: f'{q["subject"]}_{grp(q)}_{q["unit"]["publisher"]}_{q["grade"]}-{q["semester"]}_{q["unit"]["code"]}'

# ---------- 試跑單元：每個子科目 2 個（翰林；英語不分版本），題數 100–350，盡量不同年級
by = collections.defaultdict(list)
for q in Q:
    by[uid(q)].append(q)
pick = []
for g in ["國文", "歷史", "地理", "公民", "理化", "生物", "地科", "英語"]:
    cand = sorted(((len(v), k, v[0]) for k, v in by.items()
                   if grp(v[0]) == g and v[0]["unit"]["publisher"] in ("翰林", None) and 100 <= len(v) <= 350), reverse=True)
    first = cand[0]
    second = next((c for c in cand[1:] if c[2]["grade"] != first[2]["grade"]), cand[1])
    pick += [first[1], second[1]]
d = OUT / "P2_pilot"
shutil.rmtree(d, ignore_errors=True)
(d / "units").mkdir(parents=True)
index = []
for k in pick:
    qs = sorted(by[k], key=lambda q: (q["paper_id"], q["section"] or 0, q["number"] or 0))
    u = qs[0]["unit"]
    p = d / "units" / k
    p.mkdir()
    w(p / "input.jsonl", [{"id": q["id"], "type": q["type"], "section_name": q["section_name"], "score": q["score"],
                           "group_id": q["group_id"], "group_stem": q["group_stem"], "shared_text": q["shared_text"],
                           "stem": q["stem"], "options": q["options"], "answer": q["answer"], "answer_grade": q.get("answer_grade")} for q in qs])
    index.append({"unit_id": k, "科目": qs[0]["subject"], "子科目": grp(qs[0]), "出版社": u["publisher"], "年級": qs[0]["grade"],
                  "學期": qs[0]["semester"], "單元代號": u["code"], "單元名稱": u["title"], "章": u["chapter"], "題數": len(qs)})
w(d / "units_index.jsonl", index)
ex = json.load(open(R / "data/export/taxonomy/math_patterns.json", encoding="utf-8"))
(d / "format_example_math.json").write_text(json.dumps({k: ex[k] for k in list(ex)[:2]}, ensure_ascii=False, indent=1), encoding="utf-8")
print("試跑單元", len(index), "題數", sum(i["題數"] for i in index))

# ---------- 跨冊前置關係：自然、社會（翰林為參考版本）、英語（文法單元）
d3 = OUT / "P3_prereq"
shutil.rmtree(d3, ignore_errors=True)
d3.mkdir(parents=True)
U = []
for g, sems in cur["junior"].items():
    for s, subs in sems.items():
        for subj, bysub in subs.items():
            if subj not in ("自然", "社會"):
                continue
            for sub, pubs in bysub.items():
                for it in pubs.get("翰林", []):
                    U.append({"unit_id": f'{subj}_{sub}_{g}-{s}_{it["section"]}', "科目": subj, "子科目": sub, "年級": int(g), "學期": int(s),
                              "章": f'第{it["chapter"]}章 {it["chapter_title"]}', "單元": it["section"], "名稱": it["title"]})
for t in cur["english"]:
    U.append({"unit_id": f'英語_{t["id"]}', "科目": "英語", "子科目": "英語", "年級": t.get("grade"), "學期": t.get("semester"), "章": t["group"], "單元": t["id"], "名稱": t["title"]})
w(d3 / "units.jsonl", U)
print("前置關係單元", len(U), collections.Counter(u["科目"] + "/" + u["子科目"] for u in U))

# ---------- README
(d / "README.md").write_text("""# 階段 2 試跑：題型目錄＋題型回標＋難度（16 個單元、5,246 題）

## 任務
`units_index.jsonl` 列 16 個單元（8 個子科目各 2 個）。每個單元 `units/<unit_id>/input.jsonl` 是該單元全部題目。
每個單元請你**親自逐題閱讀**，完成兩件事，**不得用關鍵字規則或批次程式分類**：

### 1. 歸納題型目錄 `catalog.json`
- 先讀完整個單元的題目，歸納出這個單元會考的題型（5–15 種為宜；題少的單元可更少）。
- 題型是「考法」不是「主題」：例如「判斷化學反應式是否平衡」「由圖表判讀地形」，而不是「化學反應式」。
- 每個題型：`code`（T01、T02…）、`name`（8–20 字）、`desc`（一句話說明這種題考什麼、怎麼考）。
- 格式照 `format_example_math.json`（本題庫數學的目錄）。
- 國文、英語另加 `dimensions`（能力向度）：請依你對這科測驗的理解，提出 5–10 個能力向度（如國文：字音字形、詞義、修辭、文意理解、文化常識…；英語：字彙、文法、閱讀理解…），
  每個含 `code`（D1…）、`name`、`desc`。我們之後會與測驗藍圖的正式向度對照，所以請把你的分法與理由寫在 `catalog.json` 的 `note`。

### 2. 逐題回標 `labels.jsonl`
每題一行：`{"id": "...", "pattern": "T03", "difficulty": 3, "dimension": "D2", "confidence": "high|mid|low", "note": "一句話理由"}`
- `pattern`：本單元目錄中最貼近的一個題型代號；真的歸不進任何題型填 `null`（不要硬塞，也不要把目錄擴成每題一型）。
- `difficulty`：1–5 整數，標準：
  1 = 直接回憶單一事實或字詞；2 = 辨識或簡單套用，單一步驟；3 = 理解後判斷，或 2–3 步驟；
  4 = 需整合多個概念、圖表資訊或較長推理；5 = 跨單元整合、非典型情境、鑑別度高的難題。
  請依題目本身的認知要求判斷，不是看題幹長短；整個單元大致應有 1–5 級都出現，不要全部標 3。
- `dimension`：僅國文、英語需要；其他科填 `null`。
- 題組（同 `group_id`）可有不同題型，但題組共用文章只讀一次即可。
- 答案欄（`answer_grade` 為 C/D）可能不可靠，歸類時不要依賴答案。

## 輸出
`out/<unit_id>/catalog.json` 與 `out/<unit_id>/labels.jsonl`。
**不要自行修改 input、index 或任何腳本。** 交回後我們跑 `python scripts/backlog_check.py P2 <out資料夾>` 檢查（id 全在、代號有效、難度整數、各級分布、每題型有題），通過後驗收品質、再決定是否放量到其他單元。

## 試跑要回報的
完成後另寫 `report.md`：每單元用時／困難處、目錄分法的疑問、哪些題型不好歸類、你建議放量時改什麼。
""", encoding="utf-8")
(d3 / "README.md").write_text("""# 前置關係草稿（自然、社會、英語文法）

## 任務
`units.jsonl` 列出各科單元（自然、社會以翰林版為參考；英語為各版共用的文法單元）。請判斷「學這個單元之前，學生需要先會哪些單元」。
**逐單元思考**，不得只依章節順序自動連線。

## 規則
- 只列**直接**前置（不要列前置的前置）；每單元 0–4 個。前置可跨冊、跨年級、同科目內（自然的理化／生物／地科、社會的歷史／地理／公民視為不同子科目，除非確有跨子科依賴，例如理化的計算需要數學，數學不在本清單可忽略）。
- 不要把「同章前一節」自動當前置，除非確實依賴其概念。
- 每條邊給 `strength`：`strong`（不會前置就幾乎學不會）、`weak`（會有幫助）。只有 strong 會用於診斷追溯。
- 有把握不足的標 `review: true`（交給老師審）。

## 輸出
`out/edges.jsonl`：`{"unit_id": "...", "prereq": "...", "strength": "strong|weak", "reason": "一句話", "review": false}`
以及 `out/report.md`：各科邊數、你不確定的地方。**不要自行修改 units.jsonl 或腳本。**
交回後跑 `python scripts/backlog_check.py P3 <out資料夾>`（檢查 id 存在、無自指、無環、strong 邊的年級順序合理）。
""", encoding="utf-8")
print("README ok")
