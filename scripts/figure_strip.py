#!/usr/bin/env python3
"""擦除附圖殘留題文與單獨圖號，產生修圖規格。strip(檔名, 題文框, 圖號框) → {w:[[…]], b:[…]}（現行圖像素）"""
import re, sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "redraw")]
import cv2, numpy as np, remnant_lib as L
CAP = re.compile(r"^[▲△▶►<〈（(【\[《←→↑\s]*(地理|歷史|公民|生物|理化|地科|附|示意|歷|地|公|題組.)*圖表?[（(【\[]?[一二三四五六七八九十0-9]{1,3}[)）】\]]?[)）】\]>〉》←→↑▲\s。.]*$")
def strip(f, R, K):
    im = cv2.imread(str(L.src(f))); H, W = im.shape[:2]; px = lambda b, e: [max(0, int(b[0] * W - e)), max(0, int(b[1] * H - e)), min(W, int(b[2] * W + e) + 1), min(H, int(b[3] * H + e) + 1)]
    w = [px(b, 3 + .14 * (b[3] - b[1]) * H) for b in R + K]; g = im.copy(); zones = []
    for b in w: g[b[1]:b[3], b[0]:b[2]] = 255
    for b in R:   # 題文框靠哪一側 → 該側整條是殘字帶
        c = {"t": b[3], "b": 1 - b[1], "l": b[2], "r": 1 - b[0]}; s = min(c, key=c.get); zones.append({"t": (0, 0, 1, b[3]), "b": (0, b[1], 1, 1), "l": (0, 0, b[2], 1), "r": (b[0], 0, 1, 1)}[s])
    m = (g.min(2) < 200).astype("uint8"); z = max(5, int(.022 * max(H, W))) | 1; n, lb, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((z, z), "uint8"))); B = []
    for i in range(1, n):
        ys, xs = np.where((lb == i) & (m > 0))
        if len(ys): B.append([int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1])
    if not B: return None
    A = lambda b: (b[2] - b[0]) * (b[3] - b[1]); M = max(B, key=A); big = [b for b in B if A(b) > .12 * A(M)]; hull = [min(b[0] for b in big), min(b[1] for b in big), max(b[2] for b in big), max(b[3] for b in big)]
    for b in B:
        if b in big and not any(k[0] <= b[2] and b[0] <= k[2] and k[1] <= b[3] and b[1] <= k[3] and A(b) < 4.5 * A(k) and b[0] <= k[0] + 4 and b[2] >= k[2] - 4 for k in w[len(R):]): continue
        cx, cy = (b[0] + b[2]) / 2 / W, (b[1] + b[3]) / 2 / H; ins = hull[0] < cx * W < hull[2] and hull[1] < cy * H < hull[3]
        edge = b[0] <= 1 or b[1] <= 1 or b[2] >= W - 1 or b[3] >= H - 1
        fr = any(b[0] <= k[0] + 5 and b[2] >= k[2] - 5 and b[1] <= k[1] + 5 and b[3] >= k[3] - 5 for k in w[len(R):])   # 圖號外框
        if fr or (R and not ins and (edge or any(q[0] <= cx <= q[2] and q[1] <= cy <= q[3] for q in zones))) or (R and ins and edge and A(b) < .01 * W * H): w.append([max(0, b[0] - 2), max(0, b[1] - 2), min(W, b[2] + 2), min(H, b[3] + 2)])
    return {"w": w}
