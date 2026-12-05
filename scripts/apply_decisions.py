#!/usr/bin/env python3
"""依人工／維護者決定寫回分類。python scripts/apply_decisions.py <決定.json> [--apply]
決定.json：{"papers": {卷號: 出版社}, "questions": {題目id: [出版社, 課次]}}
國文題：unit_title／chapter 從同版本同冊同課次的現有題目抄；會覆蓋線上現值（先存回復檔 out/decisions_rollback_*.json）。"""
import argparse, collections, gzip, json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from junior_apply_review import req  # noqa: E402
from junior_review_tool import rows  # noqa: E402

R = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument("f", type=Path); ap.add_argument("--apply", action="store_true")
a = ap.parse_args()
D = json.loads(a.f.read_text(encoding="utf-8"))
title = {}
for l in gzip.open(R / "data/export/questions.jsonl.gz", "rt", encoding="utf-8"):
    q = json.loads(l)
    if q["subject"] == "國文" and q["unit"]:
        u = q["unit"]; title[(u["publisher"], q["grade"], q["semester"], u["code"])] = (u["title"], u["chapter"])
qs = D.get("questions", {}); ids = sorted(qs); cur = {}
for k in range(0, len(ids), 200):
    for r in rows("question", "id,document_id,unit_publisher,unit_code,unit_title,unit_chapter", {"id": "in.(" + ",".join(ids[k:k + 200]) + ")"}):
        cur[r["id"]] = r
gs = {}
for i in ids:
    d = cur[i]["document_id"]
    if d not in gs:
        m = __import__("re").search(r"_g(\d)s(\d)", d); gs[d] = (int(m[1]), int(m[2]))
plan = {}
for i, (pub, code) in qs.items():
    g, s = gs[cur[i]["document_id"]]
    t = title.get((pub, g, s, code))
    if not t: print("找不到單元", i, pub, code); continue
    plan[i] = {"unit_publisher": pub, "unit_subject": "國文", "unit_code": code, "unit_title": t[0], "unit_chapter": t[1]}
print(f"題 {len(plan)}／卷 {len(D.get('papers', {}))}")
if not a.apply: sys.exit()
rb = R / "out" / f"decisions_rollback_{time.strftime('%Y%m%d_%H%M%S')}.json"
docs = {r["id"]: r["publisher"] for r in rows("document", "id,publisher", {"id": "in.(" + ",".join(D.get("papers", {})) + ")"})} if D.get("papers") else {}
rb.write_text(json.dumps({"document": docs, "question": {i: {k: cur[i].get(k) for k in p} for i, p in plan.items()}}, ensure_ascii=False), encoding="utf-8")
by = collections.defaultdict(list)
for p, v in D.get("papers", {}).items(): by[v].append(p)
for v, ps in by.items(): req("PATCH", "/rest/v1/document", {"publisher": v}, {"id": "in.(" + ",".join(ps) + ")"})
g2 = collections.defaultdict(list)
for i, p in plan.items(): g2[json.dumps(p, ensure_ascii=False, sort_keys=True)].append(i)
for b, l in g2.items():
    for k in range(0, len(l), 60): req("PATCH", "/rest/v1/question", json.loads(b), {"id": "in.(" + ",".join(l[k:k + 60]) + ")"})
print("已寫入，回復檔", rb)
