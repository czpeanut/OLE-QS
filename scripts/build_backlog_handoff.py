#!/usr/bin/env python3
"""產生交給 AGENT 的逐題／逐卷作業包（handoff/）。不做任何規則歸類，只整理輸入。
  A5 國文缺單元 → handoff/A5_guowen_unit/
  A4 英語版本   → handoff/A4_english_publisher/
"""
import collections, gzip, json, shutil
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OUT = R / "handoff"
Q = [json.loads(l) for l in gzip.open(R / "data/export/questions.jsonl.gz", "rt", encoding="utf-8")]
P = {p["id"]: p for p in (json.loads(l) for l in gzip.open(R / "data/export/papers.jsonl.gz", "rt", encoding="utf-8"))}
w = lambda f, rows: f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

# ---------- A5 國文缺單元
d = OUT / "A5_guowen_unit"
shutil.rmtree(d, ignore_errors=True)
(d / "input").mkdir(parents=True)
units = collections.OrderedDict()
for q in Q:
    u = q["unit"]
    if q["subject"] == "國文" and u:
        units[(u["publisher"], q["grade"], q["semester"], u["code"])] = u["title"]
w(d / "units.jsonl", [{"publisher": k[0], "grade": k[1], "semester": k[2], "code": k[3], "title": v}
                       for k, v in sorted(units.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2], kv[0][3]))])
todo = [q for q in Q if q["subject"] == "國文" and not q["unit"] and q["status"] != "rejected"]
by_paper = collections.defaultdict(list)
for q in todo:
    by_paper[q["paper_id"]].append(q)
rec = lambda q: {"id": q["id"], "paper_id": q["paper_id"], "school": q["school"], "year": q["year"], "grade": q["grade"],
                 "semester": q["semester"], "exam_seq": q["exam_seq"], "number": q["number"], "type": q["type"],
                 "section_name": q["section_name"], "group_id": q["group_id"], "group_stem": q["group_stem"],
                 "shared_text": q["shared_text"], "stem": q["stem"], "options": q["options"], "answer": q["answer"]}
shard, n, i = [], 0, 0
for pid in sorted(by_paper):
    shard += [rec(q) for q in by_paper[pid]]
    if len(shard) >= 400:
        i += 1; w(d / "input" / f"shard_{i:03d}.jsonl", shard); shard = []
if shard:
    i += 1; w(d / "input" / f"shard_{i:03d}.jsonl", shard)
print("A5", len(todo), "題", len(by_paper), "卷", i, "個分片；候選單元", len(units))

# ---------- A4 英語版本
d = OUT / "A4_english_publisher"
shutil.rmtree(d, ignore_errors=True)
d.mkdir(parents=True)
eq = collections.defaultdict(list)
for q in Q:
    if q["subject"] == "英語" and q["status"] != "rejected":
        eq[q["paper_id"]].append(q)
rows = []
for pid, qs in sorted(eq.items()):
    p = P[pid]
    qs.sort(key=lambda q: (q["section"] or 0, q["number"] or 0))
    tags = collections.Counter(t for q in qs for t in q["textbook_tags"])
    rows.append({"paper_id": pid, "title": p["title"], "school": p["school"], "year": p["academic_year_roc"], "grade": p["grade"],
                 "semester": p["semester"], "exam_seq": p["exam_seq"], "scope_note": p["scope_note"],
                 "unit_tags": dict(tags.most_common()), "n_questions": len(qs),
                 "questions": [{"number": q["number"], "stem": q["stem"][:300],
                                "shared_text": (q["shared_text"] or "")[:1500]} for q in qs[:60]]})
w(d / "papers.jsonl", rows)
curr = json.load(open(R / "data/export/taxonomy/curriculum.json", encoding="utf-8"))["english"]
(d / "english_units.json").write_text(json.dumps(curr, ensure_ascii=False, indent=1), encoding="utf-8")
print("A4", len(rows), "卷")

# ---------- 說明文件
(OUT / "A5_guowen_unit" / "README.md").write_text("""# A5 國文缺單元：逐題歸類

## 任務
`input/shard_*.jsonl` 每行一題國文題（共 9,526 題），目前沒有單元。請**逐題閱讀**，從 `units.jsonl`（240 個既有單元：出版社、年級、學期、課名）
判斷這題考的是哪一課，**不得用關鍵字規則批次歸類**，每題都要讀題幹、選項、題組共用文字再判斷。

## 判斷原則
- 題目明顯考某一課的課文、字詞、修辭、作者、文體 → 歸到該課。出版社由題目內容與課名判斷（同一課名在不同版本不同）。
- 同一題組（`group_id` 相同）共用同一篇文章時，歸類要一致。
- 閱讀測驗、課外文章、綜合語文題，若看不出屬於哪一課 → `unit_code` 填 `null`，不要硬猜。
- 只能用 `units.jsonl` 裡的單元；年級、學期要與該題的 `grade`、`semester` 相符。
- 不確定就填 `null` 並在 `note` 說明，寧缺勿錯。

## 輸出
每個分片一個檔 `out/shard_NNN.jsonl`，每題一行：
`{"id": "...", "publisher": "翰林", "unit_code": "第四課", "confidence": "high|mid|low", "note": "判斷依據（一句話）"}`
無法歸類：`"publisher": null, "unit_code": null`。
**不要自行修改 input、units 或任何腳本**。交回後由維護者跑檢查（`python scripts/backlog_check.py A5 <out資料夾>`）與寫回。
""", encoding="utf-8")
(OUT / "A4_english_publisher" / "README.md").write_text("""# A4 英語版本：逐卷判斷出版社

## 任務
`papers.jsonl` 每行一份英語考卷（共 952 份），目前沒有出版社（康軒／翰林／南一）。請**逐卷閱讀**判斷該校該次考試用的教科書版本。
依據：考卷內容（課文用語、對話、單字、課名、範圍說明 `scope_note`）、`english_units.json` 的各版本課次對照、
以及同校同年級同學年其他卷的一致性（同校同年級通常用同一版本，但要檢查證據，不要只套用）。

## 判斷原則
- 要有具體證據（引用試卷中的課名、課文句子或單字出處）才可填版本；證據不足填 `null`。
- 先逐卷判斷，再對同校同年級的結果做一致性檢查；若互相矛盾，寫在 `note`。
- 不得用學校名稱猜版本。

## 輸出
`out/papers.jsonl`，每卷一行：
`{"paper_id": "...", "publisher": "康軒|翰林|南一|null", "confidence": "high|mid|low", "evidence": "引用的證據", "note": ""}`
**不要自行修改 input 或任何腳本**。交回後由維護者檢查與寫回。
""", encoding="utf-8")
print("README 已產生")
