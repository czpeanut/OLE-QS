#!/usr/bin/env python3
"""快速篩：有字被圖邊切到的附圖 → out/figure_quality/cut_<i>.json {檔名:{"L":n,"R":n,"T":n,"B":n}}；python scripts/figure_cutglyph.py <分片> <總片數>"""
import json, sys
import cv2, numpy as np
from figure_live import R, live
cv2.setNumThreads(1); i, n = int(sys.argv[1]), int(sys.argv[2]); O = {}
F = sorted(f for f, v in json.loads((R / "out/figure_quality/refs.json").read_text()).items() if v["lv"] == "J")[i::n]
for f in F:
    p = live(f); g = cv2.imread(str(p), 0) if p else None
    if g is None: continue
    s = 700 / max(g.shape); g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else g; h, w = g.shape; bg = np.percentile(g, 85)
    if bg < 200: continue
    ink = (g < min(bg - 60, 170)).astype(np.uint8); m = 3; k, _, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8); r = dict(L=0, R=0, T=0, B=0)
    for x, y, cw, ch, a in st[1:]:
        if a < 12 or max(cw, ch) > 46 or max(cw, ch) < 7: continue
        if x <= m and ch >= 6: r["L"] += 1
        elif x + cw >= w - m and ch >= 6: r["R"] += 1
        elif y <= m and cw >= 5: r["T"] += 1
        elif y + ch >= h - m and cw >= 5: r["B"] += 1
    if any(r.values()): O[f] = r
json.dump(O, open(R / f"out/figure_quality/cut_{i}.json", "w"), ensure_ascii=False); print(len(F), len(O))
