#!/usr/bin/env python3
"""逐份卷判斷附圖是否轉了 90 度：每份取最多 4 張，比較正向與轉正後的文字辨識分數。
  python scripts/figure_orient.py <分片 i> <總片數>   → out/figure_quality/orient_<i>.jsonl（可續跑）
"""
import collections, json, sys
from pathlib import Path

import cv2
from rapidocr_onnxruntime import RapidOCR

R = Path(__file__).resolve().parent.parent
Q = R / "out/figure_quality"
i, n = int(sys.argv[1]), int(sys.argv[2])
refs = json.loads((Q / "refs.json").read_text())
st = {r["f"]: r for r in map(json.loads, open(Q / "stats.jsonl", encoding="utf-8")) if "err" not in r}
by = collections.defaultdict(list)
for f in refs:
    if f in st and min(st[f]["w"], st[f]["h"]) > 60:
        by[f.split("/")[0]].append(f)
o = Q / f"orient_{i}.jsonl"
done = {json.loads(l)["doc"] for l in open(o, encoding="utf-8")} if o.is_file() else set()
ocr = RapidOCR(intra_op_num_threads=1, inter_op_num_threads=1)


def score(im):
    r, _ = ocr(im, use_cls=False)
    return sum(len(t) * float(s) for _, t, s in r or [] if float(s) > .6)


with open(o, "a", encoding="utf-8") as g:
    noisy = lambda d: -sum(st[f]["bgn"] for f in by[d]) / len(by[d])   # 掃描感重的先查
    for k, d in enumerate(sorted((d for d in by if "_埤頭_" not in d), key=noisy)):
        if k % n != i or d in done:
            continue
        fs = sorted(by[d], key=lambda f: -st[f]["w"] * st[f]["h"] * min(st[f]["ink"], .2))[:2]
        t = [0, 0, 0]
        for f in fs:
            im = cv2.imread(str(R / "out/figs" / f))
            if im is None:
                continue
            s = 480 / max(im.shape[:2])
            if s < 1:
                im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            a = score(im); t[0] += a
            if a > 14:          # 正向就讀得出一串字，不必再轉
                continue
            for j, v in enumerate((None, cv2.rotate(im, cv2.ROTATE_90_COUNTERCLOCKWISE), cv2.rotate(im, cv2.ROTATE_90_CLOCKWISE))):
                if v is not None:
                    t[j] += score(v)
        g.write(json.dumps({"doc": d, "n": len(by[d]), "s": [round(x, 1) for x in t]}, ensure_ascii=False) + "\n"); g.flush()
