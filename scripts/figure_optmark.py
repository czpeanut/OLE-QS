#!/usr/bin/env python3
"""選項圖裡殘留的「(A)」標號：以括號字形的幾何找候選再辨識 → out/figure_quality/optmark.json [[f,字母,[x0,y0,x1,y1],度數記號疑似]]"""
import json, re, sys
import cv2, numpy as np
from multiprocessing import Pool
from figure_live import R, live
cv2.setNumThreads(1); rec = None
def job(a):
    global rec
    f, fix = a; im = cv2.imread(str(live(f)))
    if im is None: return []
    for b in fix: cv2.rectangle(im, tuple(b[:2]), tuple(b[2:]), (255, 255, 255), -1)
    H, W = im.shape[:2]; g = im.min(2) if im.ndim == 3 else im; m = (g < 165).astype("uint8"); n, lb, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    if n > 6000: return []
    P = [(int(x), int(y), int(w), int(h), i) for i, (x, y, w, h, s) in enumerate(st) if i and 10 <= h <= 75 and .1 <= w / h <= .48 and s < .6 * w * h + 4]; out = []
    def side(p):   # 括號開口：上中下三段墨的重心
        x, y, w, h, i = p; s = lb[y:y + h, x:x + w] == i; c = lambda q: (np.where(q)[1].mean() if q.any() else 0); t, k, b = c(s[:h // 5 + 1]), c(s[2 * h // 5:3 * h // 5 + 1]), c(s[-(h // 5 + 1):]); d = (t + b) / 2 - k
        return 1 if d > .18 * w else -1 if d < -.18 * w else 0
    S = [(p, side(p)) for p in P]; Lp, Rp = [p for p, s in S if s == 1], [p for p, s in S if s == -1]
    for l in Lp:
        for r in Rp:
            h = l[3]; gap = r[0] - l[0] - l[2]
            if .25 * h < gap < 1.5 * h and abs(l[1] - r[1]) < .2 * h and .75 < r[3] / h < 1.33:
                x0, y0, x1, y1 = l[0], min(l[1], r[1]), r[0] + r[2], max(l[1] + l[3], r[1] + r[3])
                if rec is None:
                    from rapidocr_onnxruntime import RapidOCR
                    rec = RapidOCR(intra_op_num_threads=1, inter_op_num_threads=1).text_recognizer
                c = cv2.copyMakeBorder(im[max(0, y0 - 3):y1 + 3, max(0, x0 - 4):x1 + 4], 4, 4, 6, 6, cv2.BORDER_CONSTANT, value=(255, 255, 255)); t = rec([cv2.resize(c, None, fx=48 / c.shape[0], fy=48 / c.shape[0])])[0][0][0]; q = re.sub(r"[^A-Za-z0-9\u4e00-\u9fff°℃]", "", t)
                if q.upper() in "ABCD" and q: out.append([f, q.upper(), [x0, y0, x1, y1], t])
                break
    return out
if __name__ == "__main__":
    refs = json.loads((R / "out/figure_quality/refs.json").read_text()); fx = json.loads(open(sys.argv[1]).read()) if len(sys.argv) > 1 else {}
    L = [(f, fx.get(f, {}).get("w", [])) for f, r in refs.items() if r["role"] == "opt"]
    X = [x for y in Pool(4).imap_unordered(job, L, 32) for x in y]; (R / "out/figure_quality/optmark.json").write_text(json.dumps(X, ensure_ascii=False)); print(len(L), len(X), len({x[0] for x in X}))
