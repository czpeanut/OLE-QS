#!/usr/bin/env python3
"""逐張找躺著／倒著的附圖：文字框以直條為主者，比較四個方向的辨識分數 → out/figure_quality/rot_<i>.jsonl（可續跑）
  python scripts/figure_orient_all.py <分片> <總片數>"""
import json, sys
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parent.parent; Q = R / "out/figure_quality"; i, n = int(sys.argv[1]), int(sys.argv[2]); cv2.setNumThreads(1)
from rapidocr_onnxruntime import RapidOCR
o = RapidOCR(intra_op_num_threads=1, inter_op_num_threads=1); op = o.text_detector.preprocess_op[0]; op.limit_side_len, op.limit_type = 544, "max"
red = {f for m, x in json.loads((R / "docs/agent/FIGURE_REDRAW.json").read_text()).items() if not m.startswith(("line_", "edge_")) for f in x}
F = sorted(f for f, v in json.loads((Q / "refs.json").read_text()).items() if v["lv"] == "J" and f not in red)[i::n]; p = Q / f"rot_{i}.jsonl"; done = {json.loads(l)["f"] for l in open(p, encoding="utf-8")} if p.is_file() else set()
def score(im):
    r, _ = o(im, use_cls=False); return round(sum(len(t) * float(s) for _, t, s in r or [] if float(s) > .6), 1)
with open(p, "a", encoding="utf-8") as h:
    for f in F:
        if f in done: continue
        q = R / "out/redraw/png" / f; im = cv2.imread(str(q if q.is_file() else R / "out/figs" / f))
        if im is None: continue
        s = 544 / max(im.shape[:2]); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else im
        B, _ = o.text_detector(im); B = [] if B is None else B; wh = [(np.ptp(b[:, 0]), np.ptp(b[:, 1])) for b in np.asarray(B)] if len(B) else []; tall = sum(y > 1.6 * x for x, y in wh); wide = sum(x > 1.6 * y for x, y in wh); r = {"f": f, "tall": int(tall), "wide": int(wide)}
        if tall > wide or (len(wh) >= 3 and tall >= wide):
            r["s"] = [score(im), score(cv2.rotate(im, cv2.ROTATE_90_COUNTERCLOCKWISE)), score(cv2.rotate(im, cv2.ROTATE_90_CLOCKWISE))]
        elif wide >= 2:
            a = score(im)
            if a < 5: r["s"] = [a, 0, 0, score(cv2.rotate(im, cv2.ROTATE_180))]
        h.write(json.dumps(r, ensure_ascii=False) + "\n"); h.flush()
