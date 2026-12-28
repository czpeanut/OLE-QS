#!/usr/bin/env python3
"""整行題目文字截入圖中：由 leak.json＋qtext.json 算裁切建議 → out/figure_quality/line.json {檔名:{"c":[上,右,下,左],"k":...}}（像素，相對於目前成品）"""
import json, re
import cv2, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parent.parent; Q = R / "out/figure_quality"; J = lambda p: json.loads(Path(p).read_text())
T = J(R / "docs/agent/FIGURE_EDGE_TRIM.json"); Z = {}; cjk = lambda t: sum("\u4e00" <= c <= "\u9fff" for c in t)
for x in J(Q / "leak.json"):
    for h in x["hits"]:
        if cjk(h[4]) >= 5 or (h[6] == "other" and len(h[4]) > 22): Z.setdefault(x["f"], []).append(h[:4])
for f, H in J(Q / "qtext.json").items(): Z.setdefault(f, []).extend(h[:4] for h in H)
O = {}
for f, H in Z.items():
    n = R / "out/redraw/png" / f; n = n if n.is_file() else R / "out/figs" / f; g = cv2.imread(str(n), 0); o = cv2.imread(str(R / "out/figs" / f), 0)
    if g is None: continue
    h, w = g.shape; h0, w0 = o.shape; t, r, b, l = T.get(f, [0, 0, 0, 0]); bg = np.percentile(g, 90); D = g < min(bg - 45, 185); ct = cb = 0
    p = D.sum(1) <= w * .004
    for x0, y0, x1, y1 in H:
        a, c = y0 * h0 - t, y1 * h0 - t
        if c < 3 or a > h - 3: continue
        if (a + c) / 2 < h * .33:   # 上方：裁到此行下方的空白
            y = int(min(h - 1, c - (c - a) * .15)); 
            while y < h * .5 and not p[y]: y += 1
            if p[y] and y - c < (c - a) * 1.2: ct = max(ct, y + 1)
        elif (a + c) / 2 > h * .6:
            y = int(max(0, a + (c - a) * .15))
            while y > h * .5 and not p[y]: y -= 1
            if p[y] and a - y < (c - a) * 1.2: cb = max(cb, h - y)
    O[f] = {"c": [ct, 0, cb, 0], "hw": [h, w]}
(Q / "line.json").write_text(json.dumps(O, ensure_ascii=False)); print(len(O), "可裁", sum(any(v["c"]) for v in O.values()))
