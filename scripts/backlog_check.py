#!/usr/bin/env python3
"""檢查 AGENT 交回的作業包。 python scripts/backlog_check.py A5 <out資料夾>  /  A4 <out資料夾>"""
import glob, gzip, json, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
kind, out = sys.argv[1], Path(sys.argv[2])
rd = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
bad = []
if kind == "A5":
    d = R / "handoff/A5_guowen_unit"
    U = {(u["publisher"], u["grade"], u["semester"], u["code"]) for u in rd(d / "units.jsonl")}
    inp = {q["id"]: q for f in sorted(glob.glob(str(d / "input/*.jsonl"))) for q in rd(f)}
    got = {}
    for f in sorted(glob.glob(str(out / "*.jsonl"))):
        for r in rd(f):
            if r["id"] in got: bad.append((r["id"], "重複"))
            got[r["id"]] = r
    for i, r in got.items():
        q = inp.get(i)
        if not q: bad.append((i, "不在輸入")); continue
        if r.get("unit_code") is None: continue
        if (r["publisher"], q["grade"], q["semester"], r["unit_code"]) not in U: bad.append((i, "單元不存在或年級學期不符"))
        if r.get("confidence") not in ("high", "mid", "low"): bad.append((i, "confidence 無效"))
    # 同題組一致
    g = {}
    for i, r in got.items():
        gid = inp[i]["group_id"] if i in inp else None
        if gid and r.get("unit_code"): g.setdefault(gid, set()).add((r["publisher"], r["unit_code"]))
    for gid, s in g.items():
        if len(s) > 1: bad.append((gid, f"同題組單元不一致 {sorted(s)}"))
    print(f"輸入 {len(inp):,}；交回 {len(got):,}；缺 {len(set(inp) - set(got)):,}；有單元 {sum(1 for r in got.values() if r.get('unit_code')):,}；問題 {len(bad)}")
else:
    d = R / "handoff/A4_english_publisher"
    inp = {p["paper_id"] for p in rd(d / "papers.jsonl")}
    got = rd(out / "papers.jsonl")
    for r in got:
        if r["paper_id"] not in inp: bad.append((r["paper_id"], "不在輸入"))
        if r.get("publisher") not in ("康軒", "翰林", "南一", None): bad.append((r["paper_id"], "出版社無效"))
        if r.get("publisher") and not r.get("evidence"): bad.append((r["paper_id"], "缺證據"))
    print(f"輸入 {len(inp)}；交回 {len(got)}；缺 {len(inp - {r['paper_id'] for r in got})}；有版本 {sum(1 for r in got if r.get('publisher'))}；問題 {len(bad)}")
for b in bad[:30]: print(" ", b)
sys.exit(1 if bad else 0)
