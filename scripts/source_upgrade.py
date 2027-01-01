#!/usr/bin/env python3
"""粗糙附圖：以線上現行圖為模板在原卷找回同一位置，用高解析度重裁；線上已清掉的內容（題文、標號）照樣塗白。
up(檔名) → {im, sim 相似度, eff 原卷該處點陣圖的有效 dpi（None＝向量）} 或 None"""
import json, os, re, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore"); sys.path[:0] = [str(Path(__file__).resolve().parent)]
import cv2, numpy as np, pymupdf as fitz
fitz.TOOLS.mupdf_display_errors(False); cv2.setNumThreads(1)
R = Path(__file__).resolve().parent.parent; DPI = 360; Dc = {}; Pg = {}
def pages(d, dpi=55):
    if d not in Pg:
        if len(Pg) > 6: Pg.clear(); Dc.clear()
        Dc[d] = D = fitz.open(R / f"out/src_pdf/{d}.pdf"); Pg[d] = [gray(p, None, dpi) for p in D]
    return Dc[d], Pg[d]
def gray(p, r, dpi): x = p.get_pixmap(clip=r, dpi=dpi, colorspace=fitz.csGRAY, alpha=False); return np.frombuffer(x.samples, "uint8").reshape(x.height, x.width)
def png(f): return cv2.imread(str(R / "out/figs" / f))
def dpi_of(f):
    from PIL import Image
    d = Image.open(R / "out/figs" / f).info.get("dpi", (0,))[0]; return round(d) if 290 <= d <= 460 else 220
def match(g, t): _, v, _, p = cv2.minMaxLoc(cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED)); return v, p
def peaks(g, t, n=8, near=.12):
    """相似位置的前幾名（長得像的選項圖要全部比過，不能只取最高分）"""
    m = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED); o = []; h, w = t.shape; top = None
    for _ in range(n):
        _, v, _, (x, y) = cv2.minMaxLoc(m)
        if top is None: top = v
        if v < top - near or v < .45: break
        o.append((v, x, y)); m[max(0, y - h // 3):y + h // 3 + 1, max(0, x - w // 3):x + w // 3 + 1] = -1
    return o
def locate(f, im, dl):
    d = f.split("/")[0]; D, P = pages(d); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); C = []
    for k in (1, .5, 220 / dl if dl != 220 else 1):     # 2 倍清理圖等：試幾種縮放
        t = cv2.resize(g, None, fx=55 / dl * k, fy=55 / dl * k, interpolation=cv2.INTER_AREA)
        if min(t.shape) < 7 or t.std() < 3: continue
        for i, q in enumerate(P):
            if t.shape[0] <= q.shape[0] and t.shape[1] <= q.shape[1]: C += [(v, i, x, y, k, t.shape) for v, x, y in peaks(q, t)]
        if C and max(C)[0] > .8: break
    if not C or max(C)[0] < .5: return None
    top = max(C)[0]; C = sorted((c for c in C if c[0] > top - .12), reverse=True)[:14]; best = None; s0 = 72 / 55; s = 72 / 220
    for v0, i, x, y, k, (h, w) in C:
        r = fitz.Rect(x * s0 - 5, y * s0 - 5, (x + w) * s0 + 5, (y + h) * s0 + 5) & D[i].rect; q = gray(D[i], r, 220)
        for z in (1, .985, 1.015):
            t = cv2.resize(g, None, fx=220 / dl * k * z, fy=220 / dl * k * z, interpolation=cv2.INTER_AREA if dl * z >= 220 * k else cv2.INTER_CUBIC)
            if t.shape[0] > q.shape[0] or t.shape[1] > q.shape[1]: continue
            v, (X, Y) = match(q, t); e = np.abs(cv2.GaussianBlur(q[Y:Y + t.shape[0], X:X + t.shape[1]].astype("f"), (0, 0), 1.5) - cv2.GaussianBlur(t.astype("f"), (0, 0), 1.5)); e = float(e.max())     # 最大局部差：差一個字也看得出來
            if best is None or e < best[0]: best = (e, v, i, r, X, Y, t.shape)
            if v > .998: break
    if best is None or best[1] < .6: return None
    e, v, i, r, x, y, (h, w) = best; return D[i], fitz.Rect(r.x0 + x * s, r.y0 + y * s, r.x0 + (x + w) * s, r.y0 + (y + h) * s), float(v), e
def eff_dpi(p, r):
    """該處面積最大的點陣圖有效 dpi；沒有點陣圖＝None"""
    b = None
    for m in p.get_image_info():
        q = fitz.Rect(m["bbox"]); a = (q & r).get_area() if q.intersects(r) else 0
        if a > .25 * r.get_area() and (b is None or a > b[0]): b = (a, m["width"] / max(1, q.width) * 72)
    return b and round(b[1])
def up(f, dpi=DPI):
    im = png(f)
    if im is None or not os.path.isfile(R / f"out/src_pdf/{f.split('/')[0]}.pdf"): return None
    dl = dpi_of(f); z = locate(f, im, dl)
    if not z: return None
    p, r, v, er = z; x = p.get_pixmap(clip=r, dpi=dpi, alpha=False); N = np.frombuffer(x.samples, "uint8").reshape(x.height, x.width, 3)[:, :, ::-1].copy(); H, W = N.shape[:2]
    old = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).min(2); keep = cv2.dilate((old < 238).astype("uint8"), np.ones((9, 9), "uint8")); m = (N.min(2) < 225).astype("uint8")
    n, lb, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); hit = np.bincount(lb.ravel(), weights=(keep & m).ravel(), minlength=n) / np.maximum(1, st[:, 4])
    bad = hit < .35; bad[0] = False; k = cv2.dilate(bad[lb].astype("uint8"), np.ones((3, 3), "uint8")) > 0; k &= ~(keep.astype(bool) & (m > 0) & ~bad[lb]); N[k] = 255; rm = float(((m > 0) & (keep == 0) & ~bad[lb]).sum()) / max(1, m.sum()); N[(keep == 0) & (m > 0)] = 255
    lost = float(((old < 130) & (cv2.dilate((N.min(2) < 200).astype("uint8"), np.ones((9, 9), "uint8")) == 0)).sum()) / max(1, (old < 130).sum())
    return dict(im=N, sim=round(v, 3), err=round(er, 1), eff=eff_dpi(p, r), lost=round(lost, 3), cut=round(rm, 3), page=p.number + 1, rect=[round(t, 1) for t in r])
