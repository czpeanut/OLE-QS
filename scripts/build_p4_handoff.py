#!/usr/bin/env python3
"""階段 2 放量作業包（翰林版／英語共用單元；題數 ≥ 20；不含已完成的試跑單元）→ handoff/P4_<科目>/ ，並壓成 docs/handoff_zips/handoff_P4_<科目>.zip"""
import collections, gzip, json, shutil, zipfile
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OUT = R / "handoff"
Q = [json.loads(l) for l in gzip.open(R / "data/export/questions.jsonl.gz", "rt", encoding="utf-8")]
Q = [q for q in Q if q["status"] != "rejected" and q["unit"] and q["subject"] != "數學" and q["unit"]["publisher"] in ("翰林", None)]
grp = lambda q: "英語" if q["subject"] == "英語" else (q["sub_subject"] or q["subject"])
uid = lambda q: f'{q["subject"]}_{grp(q)}_{q["unit"]["publisher"]}_{q["grade"]}-{q["semester"]}_{q["unit"]["code"]}'
done = {p.stem for p in (R / "data/curriculum/junior_patterns").rglob("*.json")}
by = collections.defaultdict(list)
for q in Q:
    by[uid(q)].append(q)
w = lambda p, rows: p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
README = (OUT / "P2_pilot" / "README.md").read_text(encoding="utf-8")
README = README.replace("# 階段 2 試跑：題型目錄＋題型回標＋難度（16 個單元、5,246 題）", "# 階段 2 放量：題型目錄＋題型回標＋難度").replace("units_index.jsonl` 列 16 個單元（8 個子科目各 2 個）", "units_index.jsonl` 列本包的單元").replace("`units/<unit_id>/input.jsonl` 是該單元全部題目", "`units/<unit_id>/input.jsonl` 是該單元全部題目（題數超過 300 的單元，另附 `catalog_sample.jsonl`＝均勻抽樣 300 題，供歸納目錄用，標註仍要讀全部）")
README += """
## 放量補充（依試跑結果）
- **目錄**：題數 ≤ 300 的單元讀 `input.jsonl` 全部；超過 300 的讀 `catalog_sample.jsonl`，然後在逐題標註時若遇到目錄沒有的考法，**可在 catalog.json 補新題型（新代號接續編號）**，並在 report 註明。
- **null 的用法**：混入其他課／其他單元的題、缺圖無法判斷考法的題填 `null`，不要硬塞。
- **難度**：沿用試跑標準，不要為湊分布調高或調低；題目資料庫中另有一版舊難度，與你無關，**請不要參考也不必對齊**。
- **題數少的單元**（< 40 題）目錄 5–8 型即可。
"""
index_all = []
for g in ["國文", "歷史", "地理", "公民", "理化", "生物", "地科", "英語"]:
    d = OUT / f"P4_{g}"
    shutil.rmtree(d, ignore_errors=True)
    (d / "units").mkdir(parents=True)
    idx = []
    for k, qs in sorted(by.items()):
        if grp(qs[0]) != g or k in done or len(qs) < 20:
            continue
        qs.sort(key=lambda q: (q["paper_id"], q["section"] or 0, q["number"] or 0))
        u = qs[0]["unit"]
        p = d / "units" / k
        p.mkdir()
        rows = [{"id": q["id"], "type": q["type"], "section_name": q["section_name"], "score": q["score"], "group_id": q["group_id"],
                 "group_stem": q["group_stem"], "shared_text": q["shared_text"], "stem": q["stem"], "options": q["options"],
                 "answer": q["answer"], "answer_grade": q.get("answer_grade")} for q in qs]
        w(p / "input.jsonl", rows)
        if len(rows) > 300:
            step = len(rows) / 300
            w(p / "catalog_sample.jsonl", [rows[int(i * step)] for i in range(300)])
        idx.append({"unit_id": k, "科目": qs[0]["subject"], "子科目": g, "出版社": u["publisher"], "年級": qs[0]["grade"], "學期": qs[0]["semester"],
                    "單元代號": u["code"], "單元名稱": u["title"], "章": u["chapter"], "題數": len(qs)})
    w(d / "units_index.jsonl", idx)
    (d / "README.md").write_text(README, encoding="utf-8")
    shutil.copy(OUT / "P2_pilot" / "format_example_math.json", d / "format_example_math.json")
    z = R / "docs/handoff_zips" / f"handoff_P4_{g}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(d.rglob("*")):
            if f.is_file():
                zf.write(f, f.relative_to(OUT).as_posix())
    print(g, "單元", len(idx), "題", sum(i["題數"] for i in idx), f"{z.stat().st_size/2**20:.1f}MB")
