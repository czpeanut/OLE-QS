#!/usr/bin/env python3
"""由原卷重裁題幹圖並去掉題文：clean(檔名) → PIL 或 None（文字層找不到題文時）"""
import re, sys, warnings; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "redraw")]
import cv2, numpy as np, source_crop as C, os
from figure_remnant_pdf import lines, lcs, N, LOC
from figure_strip import CAP
from PIL import Image
OPT = re.compile(r"^[\s。？?]*[(（]\s*[A-DＡ-Ｄ]\s*[)）]")
def unframe(A, k, s):
    """圖號外框：由圖號往四方找直線；延伸到框外的線（與圖框共用）保留"""
    H, W = A.shape[:2]; D = A.min(2) < 150; cx, cy = (k[0] + k[2]) // 2, (k[1] + k[3]) // 2; hx, hy = max(2, (k[2] - k[0]) // 2), max(2, (k[3] - k[1]) // 2)
    def find(rng, f):
        for v in rng:
            if 0 <= v and f(v): return v
    cols = lambda x: x < W and D[max(0, cy - hy):cy + hy, x].mean() > .85; rows = lambda y: y < H and D[y, max(0, cx - hx):cx + hx].mean() > .85
    l, r = find(range(k[0], max(-1, k[0] - int(45 * s)), -1), cols), find(range(k[2] - 1, min(W, k[2] + int(45 * s))), cols); t, b = find(range(k[1], max(-1, k[1] - int(20 * s)), -1), rows), find(range(k[3] - 1, min(H, k[3] + int(20 * s))), rows)
    if None in (l, r, t, b): return
    e, q = int(1.6 * s) + 1, int(4 * s); on = lambda y0, y1, x0, x1: y1 > y0 and x1 > x0 and y0 >= 0 and x0 >= 0 and D[y0:y1, x0:x1].any(0 if x1 - x0 > y1 - y0 else 1).mean() > .8
    ext = {"l": on(t - q, t - 3, l - 2, l + 4) or on(b + 4, b + q, l - 2, l + 4), "r": on(t - q, t - 3, r - 3, r + 3) or on(b + 4, b + q, r - 3, r + 3), "t": on(t - 2, t + 4, l - q, l - 3) or on(t - 2, t + 4, r + 4, r + q), "b": on(b - 3, b + 3, l - q, l - 3) or on(b - 3, b + 3, r + 4, r + q)}
    if not ext["l"]: A[max(0, t - e):b + e, max(0, l - e):l + e] = 255
    if not ext["r"]: A[max(0, t - e):b + e, max(0, r - e):r + e] = 255
    if not ext["t"]: A[max(0, t - e):t + e, max(0, l + (e if ext["l"] else -e)):r + (-e if ext["r"] else e)] = 255
    if not ext["b"]: A[max(0, b - e):b + e, max(0, l + (e if ext["l"] else -e)):r + (-e if ext["r"] else e)] = 255
def crop_of(f):
    d = f.split("/")[0]; q0 = next(iter(C.Y.get(d, {})), None)
    if q0 is None:
        p = C.R / f"data/bank/{d}.yaml"
        if not p.is_file() or not os.path.isfile(C.R / f"out/src_pdf/{d}.pdf"): return None
        C.Y[d] = {x["id"]: x for x in C.yaml.load(open(p, encoding="utf-8"), Loader=C.yaml.SafeLoader)["questions"]}
    for q in C.Y[d].values():
        for v in (q.get("assets") or []) + [o.get("asset") for o in q.get("options") or []]:
            if v and v.get("file") == f and (v.get("crop") or {}).get("rect"): return d, v["crop"]["page"], C.fitz.Rect(v["crop"]["rect"])
    if f in LOC and LOC[f][2] > .75: return d, LOC[f][0], C.fitz.Rect(LOC[f][1])
def clean(f, dpi=C.DPI):
    a = crop_of(f)
    if not a: return None
    d, p, r = a; pg = C.doc(d)[p - 1]; r = r & pg.rect; L = lines(pg)
    if not L: return None
    body = "¦".join(N(q.get("stem")) + "|" + "|".join(N(o.get("content")) for o in q.get("options") or []) + "|" + N(q.get("group_stem") or "") for q in C.Y[d].values()); E, K = [], []
    for l in L:
        s = N(l[5]); cj = sum("\u4e00" <= z <= "\u9fff" for z in s); over = max(0, r.x0 - l[0]) + max(0, l[2] - r.x1)
        if CAP.match(l[5]): K.append(l); continue
        if (cj >= 5 and (over > 14 or len(s) >= 14) and lcs(s, body) >= min(len(s), 7)) or OPT.match(l[5]): E.append(l)
    for l in L:   # 段落末行
        if l in E or l in K: continue
        s = N(l[5])
        if any(0 < abs(l[1] - e[1]) < 26 and abs(l[0] - e[0]) < 26 and .8 < (l[3] - l[1]) / max(1, e[3] - e[1]) < 1.25 for e in E) and (not s or s in body) and len(l[5]) >= 1: E.append(l)
    ch = [b for l in E for b in l[6] if C.fitz.Rect(b).intersects(r)]; kc = [C.fitz.Rect(l[:4]) for l in K if C.fitz.Rect(l[:4]).intersects(r)]
    if not ch: return None
    s = dpi / 72; x = pg.get_pixmap(clip=r, dpi=dpi, alpha=False); A = np.frombuffer(x.samples, "uint8").reshape(x.height, x.width, 3).copy(); H, W = A.shape[:2]
    cv = lambda b, e=1.0: [max(0, int((b[0] - r.x0 - e) * s)), max(0, int((b[1] - r.y0 - e) * s)), min(W, int((b[2] - r.x0 + e) * s)), min(H, int((b[3] - r.y0 + e) * s))]
    for b in ch + kc: q = cv(b); A[q[1]:q[3], q[0]:q[2]] = 255
    for k in [cv(b, 0) for b in kc]: unframe(A, k, s)
    m = (A.min(2) < 215).astype("uint8"); z = int(3 * s) | 1; n, lb, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((z, z), "uint8"))); tb = [cv(b) for b in ch]; kk = [cv(b) for b in kc]
    for i in range(1, n):
        M = (lb == i) & (m > 0); ys, xs = np.where(M)
        if not len(ys): continue
        b = [xs.min(), ys.min(), xs.max() + 1, ys.max() + 1]; ar = (b[2] - b[0]) * (b[3] - b[1])
        frame = any(b[0] <= k[0] + 6 and b[1] <= k[1] + 6 and b[2] >= k[2] - 6 and b[3] >= k[3] - 6 and ar < 9 * max(1, (k[2] - k[0]) * (k[3] - k[1])) for k in kk)
        line = (b[3] - b[1] < 5 * s / 2 and any(k[0] - 8 < (b[0] + b[2]) / 2 < k[2] + 8 and 0 <= b[1] - k[3] < 5 * s for k in tb))   # 題文底線
        edge = (b[0] <= 1 or b[1] <= 1 or b[2] >= W - 1 or b[3] >= H - 1) and ar < .006 * W * H
        if frame or line or edge or len(ys) < 10: A[M] = 255; A[cv2.dilate(M.astype("uint8"), np.ones((5, 5), "uint8")) > 0] = 255
    return C.trim(Image.fromarray(A))
