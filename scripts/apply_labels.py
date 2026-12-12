#!/usr/bin/env python3
"""把 A4（英語卷版本）、A5（國文題單元）的 AGENT 成果驗收後寫回 Supabase。
  python scripts/apply_labels.py plan  <交回資料夾> [--general]   # 試跑，只列計畫
  python scripts/apply_labels.py apply <交回資料夾> [--general]   # 寫入（先存回復檔 out/labels_rollback.json）
<交回資料夾> 含 A4_english_publisher/out/papers.jsonl、A5_guowen_unit/out/shard_*.jsonl、pending.json
只改分類欄位：document.publisher、question.unit_*；已有值不覆蓋。
--general 另把「跨課綜合」（unit_code null 且 high）標成單元「綜合」（代號需使用者確認後才加）。
"""
import argparse, collections, glob, gzip, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from junior_apply_review import req  # noqa: E402
from junior_review_tool import rows  # noqa: E402

R = Path(__file__).resolve().parent.parent
OUT = R / "out"
rd = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
GENERAL = ("綜合", "跨課綜合（字音字形、詞語、成語、語文常識）")


def build(src: Path, general: bool):
    pend = json.loads((src / "pending.json").read_text(encoding="utf-8"))
    st = collections.Counter()
    # ---- A4
    hold = set()
    for c in pend["english_conflicts"]:
        hold |= set(c["papers"])
    docs = {d["id"]: d for d in rows("document", "id,publisher", {"subject": "eq.英語", "grade": "in.(7,8,9)"})}
    doc_plan = {}
    for r in rd(src / "A4_english_publisher/out/papers.jsonl"):
        pid = r["paper_id"]
        if not r.get("publisher") or r["confidence"] not in ("high", "mid"): st["A4 略過（無版本或信心低）"] += 1; continue
        if pid in hold: st["A4 略過（衝突待確認）"] += 1; continue
        if pid not in docs: st["A4 略過（卷不存在）"] += 1; continue
        if docs[pid]["publisher"]:
            st["A4 略過（已有值" + ("，相同" if docs[pid]["publisher"] == r["publisher"] else "，不同") + "）"] += 1; continue
        doc_plan[pid] = r["publisher"]; st["A4 寫入"] += 1
    # ---- A5
    got = {r["id"]: r for f in sorted(glob.glob(str(src / "A5_guowen_unit/out/shard_*.jsonl"))) for r in rd(f)}
    inp = {q["id"]: q for f in sorted(glob.glob(str(R / "handoff/A5_guowen_unit/input/*.jsonl"))) for q in rd(f)}
    Q = [json.loads(l) for l in gzip.open(R / "data/export/questions.jsonl.gz", "rt", encoding="utf-8")]
    title = {}
    pubcount = collections.defaultdict(collections.Counter)
    for q in Q:
        if q["subject"] == "國文" and q["unit"]:
            u = q["unit"]
            title[(u["publisher"], q["grade"], q["semester"], u["code"])] = (u["title"], u["chapter"])
            pubcount[q["paper_id"]][u["publisher"]] += 1
    gset = collections.defaultdict(set)
    for i, r in got.items():
        g = inp[i]["group_id"]
        if g and r.get("unit_code"): gset[g].add((r["publisher"], r["unit_code"]))
    badg = {g for g, s in gset.items() if len(s) > 1}
    q_plan, extra = {}, []
    for i, r in got.items():
        q = inp[i]
        if r.get("unit_code"):
            if r["confidence"] not in ("high", "mid"): st["A5 略過（信心低）"] += 1; continue
            if q["group_id"] in badg: st["A5 略過（同題組單元不一致，待確認）"] += 1; continue
            t, ch = title[(r["publisher"], q["grade"], q["semester"], r["unit_code"])]
            q_plan[i] = {"unit_publisher": r["publisher"], "unit_subject": "國文", "unit_code": r["unit_code"],
                         "unit_title": t, "unit_chapter": ch}
            pc = pubcount[q["paper_id"]]
            if pc and pc.most_common(1)[0][0] != r["publisher"]: extra.append(i)
            st["A5 寫入（單元）"] += 1
        elif general and r["confidence"] == "high":
            q_plan[i] = {"unit_publisher": None, "unit_subject": "國文", "unit_code": GENERAL[0], "unit_title": GENERAL[1], "unit_chapter": None}
            st["A5 寫入（綜合）"] += 1
        else:
            st["A5 不寫（無單元）"] += 1
    cur = {}
    ids = sorted(q_plan)
    for k in range(0, len(ids), 200):
        for r in rows("question", "id,unit_code,unit_publisher,unit_subject,unit_title,unit_chapter", {"id": "in.(" + ",".join(ids[k:k + 200]) + ")"}):
            cur[r["id"]] = r
    for i in ids:
        if cur.get(i, {}).get("unit_code"):
            kind = "綜合" if q_plan.pop(i)["unit_code"] == GENERAL[0] else "單元"
            st["A5 略過（已有單元）"] += 1; st[f"A5 寫入（{kind}）"] -= 1
    extra = [i for i in extra if i in q_plan]
    return doc_plan, docs, q_plan, cur, extra, st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["plan", "apply"])
    ap.add_argument("src", type=Path)
    ap.add_argument("--general", action="store_true")
    a = ap.parse_args()
    doc_plan, docs, q_plan, cur, extra, st = build(a.src, a.general)
    for k, v in sorted(st.items()): print(f"{k}: {v:,}")
    print(f"課外選文（版本與同卷多數不同）標記：{len(extra)} 題")
    if a.mode == "plan": return
    OUT.mkdir(exist_ok=True)
    (OUT / f"labels_rollback_{__import__('time').strftime('%Y%m%d_%H%M%S')}.json").write_text(json.dumps({
        "document": {i: docs[i]["publisher"] for i in doc_plan},
        "question": {i: {k: cur[i].get(k) for k in q_plan[i]} for i in q_plan if i in cur},
        "extracurricular_tags": extra}, ensure_ascii=False), encoding="utf-8")
    by = collections.defaultdict(list)
    for i, p in doc_plan.items(): by[p].append(i)
    for p, ids in by.items():
        for k in range(0, len(ids), 60):
            req("PATCH", "/rest/v1/document", {"publisher": p}, {"id": "in.(" + ",".join(ids[k:k + 60]) + ")"})
    g = collections.defaultdict(list)
    for i, p in q_plan.items(): g[json.dumps(p, ensure_ascii=False, sort_keys=True)].append(i)
    for body, ids in g.items():
        for k in range(0, len(ids), 60):
            req("PATCH", "/rest/v1/question", json.loads(body), {"id": "in.(" + ",".join(ids[k:k + 60]) + ")"})
    for k in range(0, len(extra), 100):
        req("POST", "/rest/v1/tag", [{"question_id": i, "axis": "scope", "value": "extracurricular", "is_primary": False, "labeled_by": "agent"}
                                    for i in extra[k:k + 100]])
    print(f"已寫入：卷 {len(doc_plan)}、題 {len(q_plan)}、課外選文 tag {len(extra)}")


if __name__ == "__main__":
    main()
