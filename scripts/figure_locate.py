#!/usr/bin/env python3
"""沒有裁切位置紀錄的附圖（題組共用圖等）：用影像比對在原卷找回位置 → out/figure_quality/locate.json {檔名:[頁,[x0,y0,x1,y1],相似度]}"""
import collections, json, os, re, warnings
from multiprocessing import Pool
from pathlib import Path
warnings.filterwarnings("ignore"); import cv2, numpy as np, pymupdf as fitz, yaml
R = Path(__file__).resolve().parent.parent; cv2.setNumThreads(1); Q = R / "out/figure_quality"
def job(a):
    d, F = a; out = {}
    try: D = fitz.open(R / f"out/src_pdf/{d}.pdf")
    except Exception: return out
    P = []
    for p in D: x = p.get_pixmap(dpi=55, colorspace=fitz.csGRAY, alpha=False); P.append(np.frombuffer(x.samples, "uint8").reshape(x.height, x.width))
    for f in F:
        t = cv2.imread(str(R / "out/figs" / f), 0)
        if t is None: continue
        t = cv2.resize(t, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); b = (-1,)
        if min(t.shape) < 8 or t.std() < 4: continue
        for i, g in enumerate(P):
            if t.shape[0] > g.shape[0] or t.shape[1] > g.shape[1]: continue
            _, v, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED))
            if v > b[0]: b = (v, i, x, y)
        if b[0] > .55: s = 72 / 55; out[f] = [b[1] + 1, [round(b[2] * s, 1), round(b[3] * s, 1), round((b[2] + t.shape[1]) * s, 1), round((b[3] + t.shape[0]) * s, 1)], round(float(b[0]), 3)]
    return out
if __name__ == "__main__":
    S = json.loads((Q / "refs.json").read_text()); have = set()
    G = collections.defaultdict(list)
    for f, r in S.items():
        d = f.split("/")[0]
        if r["role"] == "shared" and os.path.isfile(R / f"out/src_pdf/{d}.pdf"): G[d].append(f)
    X = {}
    for o in Pool(4).imap_unordered(job, list(G.items()), 4): X.update(o)
    (Q / "locate.json").write_text(json.dumps(X, ensure_ascii=False)); print(sum(map(len, G.values())), len(X), "≥.9:", sum(v[2] > .9 for v in X.values()), "≥.8:", sum(v[2] > .8 for v in X.values()))
