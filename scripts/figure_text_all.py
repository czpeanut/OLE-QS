#!/usr/bin/env python3
"""把附圖（線上版）裡的每個文字框都辨識出來，含短字 → out/figure_quality/txt_<i>.jsonl（可續跑）
  python scripts/figure_text_all.py <清單.json> <分片> <總片數> [秒數]"""
import json, sys, time
import cv2
from figure_live import R, live
cv2.setNumThreads(1); from rapidocr_onnxruntime import RapidOCR
L, i, n = json.loads(open(sys.argv[1]).read()), int(sys.argv[2]), int(sys.argv[3]); lim = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9; t0 = time.time()
o = RapidOCR(intra_op_num_threads=1, inter_op_num_threads=1); op = o.text_detector.preprocess_op[0]; op.limit_side_len, op.limit_type = 544, "max"
p = R / f"out/figure_quality/txt_{i}.jsonl"; done = {json.loads(l)["f"] for l in open(p, encoding="utf-8")} if p.is_file() else set()
with open(p, "a", encoding="utf-8") as h:
    for f in L[i::n]:
        if f in done: continue
        if time.time() - t0 > lim: break
        im = cv2.imread(str(live(f)))
        if im is None: continue
        s = 700 / max(im.shape[:2]); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else im; im = cv2.copyMakeBorder(im, 8, 8, 8, 8, cv2.BORDER_CONSTANT, value=(255, 255, 255)); H, W = im.shape[:2]
        B, _ = o.text_detector(im); B = [] if B is None else B; bx = [(max(0, int(b[:, 0].min()) - 1), max(0, int(b[:, 1].min()) - 1), int(b[:, 0].max()) + 2, int(b[:, 1].max()) + 2) for b in B][:40]
        z = o.text_recognizer([im[b:d, a:c] for a, b, c, d in bx])[0] if bx else []
        T = [[round((a - 8) / (W - 16), 3), round((b - 8) / (H - 16), 3), round((c - 8) / (W - 16), 3), round((d - 8) / (H - 16), 3), t, round(float(q), 2)] for (a, b, c, d), (t, q) in zip(bx, z)]
        h.write(json.dumps({"f": f, "wh": [W - 16, H - 16], "t": T}, ensure_ascii=False) + "\n"); h.flush()
