#!/usr/bin/env python3
"""版權疑慮題下架：web/lib/data/copyright_blocked.json 內的題 → status rejected、flag tag 版權疑慮，並從 counts.json 扣掉。
  python scripts/apply_copyright_block.py plan|apply
回復檔 out/copyright_rollback_*.json（原 status）。可重跑：已是 rejected 的題不再扣題數。
"""
import collections, json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from junior_apply_review import req  # noqa: E402
from junior_review_tool import rows  # noqa: E402

R = Path(__file__).resolve().parent.parent
FLAG = "版權疑慮"
ids = json.loads((R / "web/lib/data/copyright_blocked.json").read_text(encoding="utf-8"))
qs, docs = {}, {}
for k in range(0, len(ids), 100):
    for r in rows("question", "id,status,document_id,unit_subject,unit_code,unit_publisher", {"id": "in.(" + ",".join(ids[k:k + 100]) + ")"}):
        qs[r["id"]] = r
dids = sorted({q["document_id"] for q in qs.values()})
for k in range(0, len(dids), 40):
    for d in rows("document", "id,subject,grade,semester", {"id": "in.(" + ",".join(dids[k:k + 40]) + ")"}):
        docs[d["id"]] = d
todo = [i for i in ids if i in qs and qs[i]["status"] != "rejected"]
print(f"清單 {len(ids)}；資料庫找到 {len(qs)}；待下架 {len(todo)}")
if sys.argv[1] != "apply":
    sys.exit()
(R / "out").mkdir(exist_ok=True)
(R / "out" / f"copyright_rollback_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(
    json.dumps({i: qs[i]["status"] for i in todo}, ensure_ascii=False), encoding="utf-8")
for k in range(0, len(todo), 60):
    c = todo[k:k + 60]
    req("PATCH", "/rest/v1/question", {"status": "rejected"}, {"id": "in.(" + ",".join(c) + ")"})
    req("DELETE", "/rest/v1/tag", params={"axis": "eq.flag", "value": f"eq.{FLAG}", "question_id": "in.(" + ",".join(c) + ")"})
    req("POST", "/rest/v1/tag", [{"question_id": i, "axis": "flag", "value": FLAG, "is_primary": False, "labeled_by": "agent"} for i in c])
print("已下架", len(todo))
f = R / "web/lib/data/counts.json"
cn = json.loads(f.read_text(encoding="utf-8"))
unit = collections.Counter(); subj = collections.Counter(); miss = 0
for i in todo:
    q, d = qs[i], docs[qs[i]["document_id"]]
    subj[d["subject"]] += 1
    if q["unit_code"]:
        unit[(d["subject"], d["grade"], d["semester"], q["unit_subject"], q["unit_code"], q["unit_publisher"] or "")] += 1
for u in cn["units"]:
    k = tuple(u[:6])
    if k in unit:
        u[6] = max(0, u[6] - unit.pop(k))
miss = sum(unit.values())
for s, n in subj.items():
    if s in cn["subjects"]:
        cn["subjects"][s] -= n
f.write_text(json.dumps(cn, ensure_ascii=False), encoding="utf-8")
print("counts.json 已扣：科目", dict(subj), "；單元對不到", miss)
