#!/usr/bin/env python3
"""用原卷 PDF 文字層確認殘留題文：圖中文字框 ∈ 裁切框附近的「整行內文」且該行超出圖或屬題文 → out/figure_quality/remnant_pdf.json [[f,[[x0,y0,x1,y1,文字,整行]]]]"""
import collections, glob, json, os, re, warnings
from multiprocessing import Pool
from pathlib import Path
warnings.filterwarnings("ignore"); import pymupdf as fitz, yaml
R = Path(__file__).resolve().parent.parent; Q = R / "out/figure_quality"; LD = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
LOC = json.loads((Q / 'locate.json').read_text()) if (Q / 'locate.json').is_file() else {}
N = lambda t: re.sub(r"[^\w\u4e00-\u9fff]", "", t or "").lower()
def lines(pg):
    """同一水平列的字併成一行（間距 < 2.2 字）"""
    C = [(c["bbox"], c["c"]) for b in pg.get_text("rawdict")["blocks"] for l in b.get("lines", []) if abs(l["dir"][1]) < .1 for s in l["spans"] for c in s["chars"] if c["c"].strip()]
    C.sort(key=lambda z: (round((z[0][1] + z[0][3]) / 2 / 5), z[0][0])); L = []
    for b, ch in C:
        for l in L[-14:]:
            if abs((b[1] + b[3]) / 2 - l[4]) < 4 and -2 < b[0] - l[2] < 2.2 * (b[3] - b[1]): l[2] = b[2]; l[1] = min(l[1], b[1]); l[3] = max(l[3], b[3]); l[5] += ch; l[6].append(b); break
        else: L.append([b[0], b[1], b[2], b[3], (b[1] + b[3]) / 2, ch, [b]])
    return L
def lcs(a, b):
    m = 0
    for i in range(len(a)):
        while i + m + 1 <= len(a) and a[i:i + m + 1] in b: m += 1
    return m
def job(a):
    d, F = a; out = []; y = yaml.load(open(R / f"data/bank/{d}.yaml", encoding="utf-8"), Loader=LD); X = {}
    for q in y["questions"]:
        for v in (q.get("assets") or []) + [o.get("asset") for o in q.get("options") or []]:
            c = (v or {}).get("crop") or {}
            if c.get("rect"): X.setdefault(v["file"], (c["page"], c["rect"]))
    for f, _ in F:
        if f not in X and f in LOC and LOC[f][2] > .75: X[f] = (LOC[f][0], LOC[f][1])
    body = "¦".join(N(q.get("stem")) + "|" + "|".join(N(o.get("content")) for o in q.get("options") or []) + "|" + N(q.get("group_stem") or "") for q in y["questions"])
    try: D = fitz.open(R / f"out/src_pdf/{d}.pdf")
    except Exception: return []
    M = {}
    for f, T in F:
        if f not in X or not T: continue
        p, r = X[f]
        if p > len(D): continue
        if p not in M: M[p] = lines(D[p - 1])
        L = [l for l in M[p] if l[2] > r[0] - 12 and l[0] < r[2] + 12 and l[3] > r[1] - 12 and l[1] < r[3] + 12]; H = []
        for x0, y0, x1, y1, t, c in T:
            n = N(t)
            if len(n) < 2: continue
            for l in L:
                s = N(l[5]); w = N("".join(ch for ch, b in zip(l[5], l[6]) if r[0] - 6 < (b[0] + b[2]) / 2 < r[2] + 6)); k = lcs(n, w)
                if k < max(2, .6 * len(n)) or abs(l[4] - (r[1] + (y0 + y1) / 2 * (r[3] - r[1]))) > 16: continue
                over = max(0, r[0] - l[0]) + max(0, l[2] - r[2]); cj = sum("\u4e00" <= z <= "\u9fff" for z in s); b = lcs(s, body) >= min(len(s), 8)
                if b and cj >= 5 and (over > 14 or len(s) >= 12): H.append([x0, y0, x1, y1, t, l[5][:60], round(over), len(s)]); break
        if H: out.append([f, H])
    return out
if __name__ == "__main__":
    S = json.loads((Q / "refs.json").read_text()); G = collections.defaultdict(list)
    for p in glob.glob(str(Q / "txt_*.jsonl")):
        for l in open(p, encoding="utf-8"): r = json.loads(l); G[r["f"].split("/")[0]].append((r["f"], r["t"]))
    J = [(d, F) for d, F in G.items() if os.path.isfile(R / f"out/src_pdf/{d}.pdf") and os.path.isfile(R / f"data/bank/{d}.yaml")]
    O = [x for y in Pool(4).imap_unordered(job, J, 8) for x in y]; (Q / "remnant_pdf.json").write_text(json.dumps(O, ensure_ascii=False)); print(len(J), "卷", sum(len(F) for _, F in J), "圖", "命中", len(O), collections.Counter(S[f]["role"] for f, _ in O))
