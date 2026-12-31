#!/usr/bin/env python3
"""每張國中附圖對回原卷：來源解析度、是否整頁掃描、重裁是否較好 → out/figure_quality/survey_<i>.jsonl（可續跑）
  python scripts/source_survey.py <分片> <總片數>"""
import collections, json, os, sys
from source_upgrade import R, up, png, pages, fitz
Q = R / "out/figure_quality"; i, n = int(sys.argv[1]), int(sys.argv[2]); P = Q / f"survey_{i}.jsonl"
S = json.loads((Q / "refs.json").read_text()); G = collections.defaultdict(list); done = {json.loads(l)["f"] for l in open(P, encoding="utf-8")} if P.is_file() else set()
for f, r in S.items():
    if r["lv"] == "J" and f not in done: G[f.split("/")[0]].append(f)
with open(P, "a", encoding="utf-8") as h:
    for d in sorted(G)[i::n]:
        if not os.path.isfile(R / f"out/src_pdf/{d}.pdf"): o = {"scan": None}; ok = False
        else:
            try: D, _ = pages(d); o = {"scan": sum(len(p.get_text()) for p in D) < 150 * len(D)}; ok = True
            except Exception as e: o = {"scan": None, "err": repr(e)[:60]}; ok = False
        for f in G[d]:
            try: u = up(f) if ok else None
            except Exception as e: u = None; o = {**o, "err": repr(e)[:60]}
            h.write(json.dumps({"f": f, **o, **({k: v for k, v in u.items() if k != "im"} if u else {"sim": 0})}, ensure_ascii=False) + "\n")
        h.flush()
