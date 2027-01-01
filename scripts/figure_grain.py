#!/usr/bin/env python3
"""附圖顆粒感評分 → out/figure_quality/grain.json {檔名: {spk 每 10 萬像素孤立碎點, nz 灰階區雜訊, jag 筆畫毛邊, blur, res 有效解析度, score}}
  python scripts/figure_grain.py [級別 J|S|JS]"""
import json, sys
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
cv2.setNumThreads(1); R = Path(__file__).resolve().parent.parent; Q = R / "out/figure_quality"
def one(f):
    im = cv2.imread(str(R / "out/figs" / f), 0)
    if im is None or min(im.shape) < 24: return f, None
    h, w = im.shape; k = 700 / max(h, w)
    if k < 1: im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); h, w = im.shape
    ink = (im < 140).astype("uint8"); n, lb, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8); a = st[1:, 4]; spk = float((a <= 6).sum()) / (h * w) * 1e5
    # 白底上的孤立雜點：周圍 17px 內幾乎沒有其他墨水；與規則網點、人口點圖不同，雜點大小不一
    big = np.isin(lb, 1 + np.where(a > 12)[0]).astype("uint8"); far = cv2.dilate(big, np.ones((13, 13), "uint8")) == 0; T = [i for i in np.where(a <= 6)[0] + 1]; iso = 0
    if T: x, y = st[T, 0] + st[T, 2] // 2, st[T, 1] + st[T, 3] // 2; iso = float(far[np.minimum(y, h - 1), np.minimum(x, w - 1)].sum()) / max(1.0, far.sum()) * 1e4
    md = cv2.medianBlur(im, 5); d = np.abs(im.astype("int16") - md); g = cv2.dilate(cv2.morphologyEx(md, cv2.MORPH_GRADIENT, np.ones((3, 3), "uint8")), np.ones((5, 5), "uint8")) < 18
    nz = float(d[g].mean()) if g.sum() > 200 else 0; dirty = float(((im[g] < 250)).mean()) if g.sum() > 200 else 0
    # 毛邊：平滑前後墨水輪廓差異
    s = (cv2.GaussianBlur(im, (0, 0), 1.6) < 140).astype("uint8"); e = cv2.morphologyEx(ink, cv2.MORPH_GRADIENT, np.ones((3, 3), "uint8")).sum(); jag = float((s != ink).sum()) / max(1, e)
    lap = cv2.Laplacian(im, cv2.CV_32F); sh = float(np.percentile(np.abs(lap), 99.5))
    return f, dict(spk=round(spk, 1), iso=round(iso, 2), nz=round(nz, 2), dirty=round(dirty, 2), jag=round(jag, 3), sharp=round(sh), wh=[w, h])
if __name__ == "__main__":
    lv = sys.argv[1] if len(sys.argv) > 1 else "J"; S = json.loads((Q / "refs.json").read_text()); F = [f for f, r in S.items() if r["lv"] in lv]
    X = {f: v for f, v in Pool(4).imap_unordered(one, F, 64) if v}; (Q / "grain.json").write_text(json.dumps(X, ensure_ascii=False)); print(len(F), len(X))
