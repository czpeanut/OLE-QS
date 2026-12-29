#!/usr/bin/env python3
"""附圖裁切位置與題目位置不同頁（或同頁但相隔很遠）→ out/figure_quality/wrongpage.json [[f,圖頁,圖框,[題頁…],差]]"""
import collections, gzip, json, os, re, warnings
from multiprocessing import Pool
from pathlib import Path
warnings.filterwarnings("ignore"); import pymupdf as fitz, yaml
R = Path(__file__).resolve().parent.parent; Q = R / "out/figure_quality"; N = lambda t: re.sub(r"[^\w\u4e00-\u9fff]", "", re.sub(r"!\[.*?\]\(.*?\)|\\[a-z]+|</?u>", "", t or "")).lower()
LOC = json.loads((Q / "locate.json").read_text())
def job(a):
    d, F, S = a; out = []
    try: D = fitz.open(R / f"out/src_pdf/{d}.pdf")
    except Exception: return out
    P = [N(p.get_text()) for p in D]
    if sum(map(len, P)) < 800: return out
    X = {}; y = yaml.load(open(R / f"data/bank/{d}.yaml", encoding="utf-8"), Loader=yaml.SafeLoader)
    for q in y["questions"]:
        for v in (q.get("assets") or []) + [o.get("asset") for o in q.get("options") or []]:
            c = (v or {}).get("crop") or {}
            if c.get("rect"): X.setdefault(v["file"], (c["page"], c["rect"]))
    def pages(t):
        t = N(t); g = [t[i:i + 9] for i in range(0, max(1, len(t) - 8), 5)][:40]; c = [sum(k in p for k in g) for p in P]; m = max(c) if c else 0
        return [i + 1 for i, v in enumerate(c) if m >= 2 and v >= .5 * m] if len(t) >= 14 else []
    for f, qs in F:
        x = X.get(f) or (LOC[f][:2] if f in LOC and LOC[f][2] > .75 else None)
        if not x or x[0] > len(P): continue
        pg = set()
        for q in qs: pg |= set(pages(S[q][0])) | set(pages(S[q][1]))
        if pg and x[0] not in pg: out.append([f, x[0], x[1], sorted(pg), min(abs(x[0] - p) for p in pg)])
    return out
if __name__ == "__main__":
    ref = json.loads((Q / "refs.json").read_text()); G = collections.defaultdict(list); S = collections.defaultdict(dict)
    for f, r in ref.items():
        d = f.split("/")[0]
        if os.path.isfile(R / f"out/src_pdf/{d}.pdf"): G[d].append((f, r["q"]))
    for l in gzip.open(R / "data/export/questions.jsonl.gz", "rt", encoding="utf-8"):
        i = re.search(r'"id": ?"([^"]+)"', l)[1]; d = re.sub(r"_s\d+_\w+$", "", i)
        if d in G: r = json.loads(l); S[d][i] = (r["stem"] + "".join(o["text"] for o in r["options"]), (r["group_stem"] or ""))
    J = [(d, [(f, [q for q in qs if q in S[d]]) for f, qs in F], S[d]) for d, F in G.items()]
    X = [x for y in Pool(4).imap_unordered(job, J, 8) for x in y]; X.sort(); (Q / "wrongpage.json").write_text(json.dumps(X, ensure_ascii=False)); print(len(X), collections.Counter((ref[x[0]]["role"], min(x[4], 3)) for x in X))
