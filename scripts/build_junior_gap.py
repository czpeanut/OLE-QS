#!/usr/bin/env python3
"""國中題量不足單元 → 補題專案交接檔。
python scripts/build_junior_gap.py [--target 50]  → docs/agent/J1.json（緊湊 JSON）、docs/JUNIOR_GAPS.xlsx（人看）
單元基準：數學、自然用翰林節次（各版本節次對齊，題數跨版本合併）；國文、社會各版本分開；英語用共用文法主題 B1–B6。
"""
import argparse, collections, gzip, json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("--target", type=int, default=50); a = ap.parse_args()
T = a.target
Q = [json.loads(l) for l in gzip.open(R / "data/export/questions.jsonl.gz", "rt", encoding="utf-8")]
Q = [q for q in Q if q["status"] != "rejected" and q["unit"]]
cur = json.load(open(R / "data/export/taxonomy/curriculum.json", encoding="utf-8"))
SJ = {"數學": "ma", "國文": "zh", "英語": "en", "理化": "pc", "生物": "bi", "地科": "es", "歷史": "hi", "地理": "ge", "公民": "ci"}
ALIGNED = {"數學", "自然"}


def key(subj, sub, pub, g, m, code):
    return (subj, sub or subj, "*" if subj in ALIGNED else pub, g, m, code)


cnt, seeds = collections.Counter(), collections.defaultdict(list)
for q in Q:
    u = q["unit"]
    if q["subject"] == "英語":
        k = ("英語", "英語", "*", None, None, u["code"])
    else:
        k = key(q["subject"], u["subject"] if q["subject"] != u["subject"] else "", u["publisher"], q["grade"], q["semester"], u["code"])
    cnt[k] += 1
    if q.get("answer_grade") in ("A", "B") and q.get("standalone") and len(seeds[k]) < 5:
        seeds[k].append(q["id"])
units = []
for g, ss in cur["junior"].items():
    for m, subs in ss.items():
        for subj, bysub in subs.items():
            for sub, pubs in bysub.items():
                for pub, items in pubs.items():
                    if subj in ALIGNED and pub != "翰林":
                        continue
                    for it in items:
                        code = it.get("lesson") or it.get("section")
                        k = key(subj, sub, pub, int(g), int(m), code)
                        ch = f'第{it["chapter"]}章 {it["chapter_title"]}' if "chapter" in it else it.get("kind", "")
                        units.append((k, it["title"], ch))
for t in cur["english"]:
    if t.get("grade"):
        units.append((("英語", "英語", "*", t["grade"], t["semester"], t["id"]), t["title"], t["group"]))
ekey = lambda k: ("英語", "英語", "*", None, None, k[5]) if k[0] == "英語" else k
rows = []
for k, title, ch in units:
    n = cnt[ekey(k)]
    if n < T:
        rows.append((n, k, title, ch, seeds[ekey(k)]))
rows.sort(key=lambda r: (r[0], r[1][0], r[1][1], str(r[1][3]), str(r[1][4]), r[1][5]))
need = sum(T - r[0] for r in rows)
recs = [{"t": "H", "v": 1, "r": "J1", "n": len(rows), "q": need, "x": {"T": T}, "p": "docs/agent/CODEBOOK.json", "f": "J1_ret.json"},
        {"t": "C", "c": "GEN", "x": {"T": T, "mix": {"single": 0.7, "multiple": 0, "fill": 0.2, "calc": 0.1}, "d": {"1": 0.15, "2": 0.35, "3": 0.3, "4": 0.15, "5": 0.05}}}]
for n, k, title, ch, sd in rows:
    rec = {"t": "U", "j": SJ.get(k[1], k[1]), "p": k[2], "g": k[3], "m": k[4], "u": k[5], "n": n, "q": T - n, "h": ch, "k": title}
    if sd:
        rec["r"] = sd
    recs.append(rec)
(R / "docs/agent/J1.json").write_text(json.dumps(recs, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
wb = Workbook(); ws = wb.active; ws.title = f"不足{T}題的單元"
ws.append(["現有題數", "需補", "科目", "子科目", "版本", "年級", "學期", "單元代號", "單元名稱", "章／類別"])
for n, k, title, ch, sd in rows:
    ws.append([n, T - n, k[0], k[1], "各版共用" if k[2] == "*" else k[2], k[3], k[4], k[5], title, ch])
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E79")
ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
for col, w in zip("ABCDEFGHIJ", (9, 7, 7, 8, 9, 6, 6, 12, 40, 24)):
    ws.column_dimensions[col].width = w
sm = wb.create_sheet("各科統計", 0)
sm.append(["科目", "子科目", "版本", "基準單元數", f"不足{T}題", "其中 0 題", "需補題數"])
allc = collections.Counter((k[0], k[1], k[2]) for k, _, _ in units)
lack = collections.defaultdict(lambda: [0, 0, 0])
for n, k, *_ in rows:
    x = lack[(k[0], k[1], k[2])]; x[0] += 1; x[1] += n == 0; x[2] += T - n
for kk in sorted(allc):
    x = lack[kk]; sm.append([kk[0], kk[1], "各版共用" if kk[2] == "*" else kk[2], allc[kk], x[0], x[1], x[2]])
sm.append(["合計", "", "", sum(allc.values()), len(rows), sum(r[0] == 0 for r in rows), need])
for c in sm[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E79")
for col in "ABCDEFG":
    sm.column_dimensions[col].width = 12
wb.save(R / "docs/JUNIOR_GAPS.xlsx")
print(f"基準單元 {len(units)}；不足 {T} 題 {len(rows)}（0 題 {sum(r[0]==0 for r in rows)}）；需補 {need:,} 題")
for r in sm.iter_rows(values_only=True):
    print(r)
