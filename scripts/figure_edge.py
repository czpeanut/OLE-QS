#!/usr/bin/env python3
"""找圖緣殘字（截圖時切到鄰行，只剩半排字）並算出裁切量。
  python scripts/figure_edge.py → out/figure_quality/edge.json  {檔名: [上,右,下,左]}，每邊 0 或 (裁切像素, 殘字高, 筆劃段數, 橫跨比例)
"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parent.parent; Q = R / "out/figure_quality"
def runs(v): v = np.concatenate([[0], v.astype(np.int8), [0]]); d = np.diff(v); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))
def side(D):
    """D：深色遮罩，檢查最上緣。回傳要裁的列數（0＝沒有殘字）"""
    H, W = D.shape; r = runs(D[:2].any(0)); r = [q for q in r if q[1] - q[0] >= 1]
    if len(r) < 5 or max(b - a for a, b in r) > max(14, W * .07) or sum(b - a for a, b in r) > W * .5: return 0
    p = D.sum(1); lim = min(int(H * .16), 60); blank = p <= max(0, W * .002)
    for y in range(2, lim):
        if blank[y:y + 3].all():
            z = y
            while z < H and blank[z]: z += 1
            s = D[:y]; c = np.where(s.any(0))[0]
            if len(runs(s.any(0))) < 4 or z >= H * .5: return 0
            return int(z - min(4, (z - y) // 2)), int(y), len(runs(s.any(0))), round(float((c[-1] - c[0]) / W), 2)
    return 0
def one(f):
    g = cv2.imread(str(R / "out/figs" / f), 0)
    if g is None or min(g.shape) < 60: return f, None
    bg = np.percentile(g, 85); D = g < min(bg - 60, 170)
    if bg < 200: return f, None
    v = [side(D), side(np.rot90(D)), side(D[::-1]), side(np.rot90(D, -1))]
    return f, v if any(v) else None
if __name__ == "__main__":
    cv2.setNumThreads(1); F = [f for f, v in json.loads((Q / "refs.json").read_text()).items() if v["lv"] == "J" and "_埤頭_" not in f]
    with ProcessPoolExecutor(4) as ex: O = {f: v for f, v in ex.map(one, F, chunksize=200) if v}
    (Q / "edge.json").write_text(json.dumps(O, ensure_ascii=False)); print(len(F), "→ 殘字", len(O))
