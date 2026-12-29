#!/usr/bin/env python3
"""由原卷 PDF 重裁選項圖：以文字層 (A)(B)(C)(D) 的位置＋原裁切框的共同位移，算出每一格
  auto(qid) → (doc, 頁碼, {標號: rect}, {標號: 標號框})；render(doc,頁,rect,遮白框) → PIL（360 dpi，已修白邊）"""
import itertools, json, re, warnings
from pathlib import Path
warnings.filterwarnings("ignore"); import pymupdf as fitz, yaml
from PIL import Image, ImageChops, ImageDraw
R = Path(__file__).resolve().parent.parent; DPI = 360; Y = {}; Dc = {}
def bank(q):
    d = re.sub(r"_s\d+_\w+$", "", q)
    if d not in Y: Y[d] = {x["id"]: x for x in yaml.load(open(R / f"data/bank/{d}.yaml", encoding="utf-8"), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))["questions"]}
    return d, Y[d][q]
def doc(d):
    if d not in Dc: Dc[d] = fitz.open(R / f"out/src_pdf/{d}.pdf")
    return Dc[d]
def labels(pg):
    """頁上所有選項標號 [(字母, Rect)]"""
    cs = [(c["c"], fitz.Rect(c["bbox"])) for b in pg.get_text("rawdict")["blocks"] if b["type"] == 0 for l in b["lines"] for s in l["spans"] for c in s["chars"] if c["c"].strip()]
    cs = [(c.translate(str.maketrans("ＡＢＣＤＥ（）", "ABCDE()")), r) for c, r in cs]; out = []
    for i, (c, r) in enumerate(cs):
        if c in "ABCD" and 0 < i < len(cs) - 1:
            a, z = cs[i - 1], cs[i + 1]
            if a[0] == "(" and z[0] == ")" and abs(a[1].y0 - r.y0) < 8 and abs(z[1].x0 - r.x0) < 30: out.append((c, a[1] | r | z[1]))
        if c in "ⒶⒷⒸⒹ": out.append(("ABCD"["ⒶⒷⒸⒹ".index(c)], r))
    return out
def opts(q):
    d, x = bank(q); o = {}
    for k in x.get("options") or []:
        a = k.get("asset") or {}; c = a.get("crop") or {}
        if c.get("rect"): o[k["label"]] = (c["page"], fitz.Rect(c["rect"]), a["file"])
    return d, o
def quad(L, U):
    near = {k: [r for c, r in L if c == k and r.intersects(U + (-140, -140, 140, 140))] for k in "ABCD"}; best = None
    if not all(near.values()): return None
    for t in itertools.product(*(near[k] for k in "ABCD")):
        a, b, c, e = t; row = lambda p, q: abs(p.y0 - q.y0); col = lambda p, q: abs(p.x0 - q.x0)
        s = []
        if a.x0 < b.x0 < c.x0 < e.x0: s.append(row(a, b) + row(b, c) + row(c, e) + (e.x0 - a.x0) * .1)
        if a.x0 < b.x0 and c.x0 < e.x0 and a.y0 < c.y0: s.append(row(a, b) + row(c, e) + col(a, c) + col(b, e) + (c.y0 - a.y0 + b.x0 - a.x0) * .1)
        if a.y0 < b.y0 < c.y0 < e.y0: s.append(col(a, b) + col(b, c) + col(c, e) + (e.y0 - a.y0) * .1)
        if not s: continue
        B = a | b | c | e; m = min(s) + .3 * (abs(B.x0 - U.x0) + abs(B.y0 - U.y0))
        if best is None or m < best[0]: best = (m, dict(zip("ABCD", t)))
    return best
def auto(q):
    d, o = opts(q)
    if len(o) < 2: return None
    p = max({v[0] for v in o.values()}, key=lambda z: sum(v[0] == z for v in o.values())); D = doc(d)
    if p > len(D): return None
    U = fitz.Rect(next(iter(v[1] for v in o.values() if v[0] == p)))
    for v in o.values():
        if v[0] == p: U |= v[1]
    b = quad(labels(D[p - 1]), U)
    if not b: return None
    lb = b[1]; of = {}; ls = list(lb.values()); ctr = lambda z: fitz.Point((z.x0 + z.x1) / 2, (z.y0 + z.y1) / 2)
    for pp, r, _ in o.values():
        if pp != p: continue
        n = [l for l in ls if ctr(l) in r + (-2, -2, 2, 2)]
        if len(n) > 1: continue                                      # 一框含兩個選項
        c = [(r.x0 - l.x0 + .4 * max(0, r.y0 - l.y0, l.y0 - r.y1), l) for l in ls if l.x0 - 6 <= r.x0 and r.x0 - l.x0 < 70 and r.y0 - 30 < l.y0 < r.y1 + 12] or [(abs(ctr(l).x - ctr(r).x), l) for l in ls if r.x0 < ctr(l).x < r.x1 and r.y0 - 30 < l.y0 < r.y1 + 12]
        if c: l = min(c, key=lambda z: z[0])[1]; of[tuple(l)] = (r.x0 - l.x0, r.y0 - l.y0, r.x1 - l.x0, r.y1 - l.y0)
    if not of: return None
    V = list(of.values()); md = lambda i: sorted(v[i] for v in V)[len(V) // 2]; G = [v for v in V if abs(v[0] - md(0)) + abs(v[1] - md(1)) + abs(v[3] - md(3)) < 45] or V
    f = [min(v[0] for v in G), min(v[1] for v in G), max(v[2] for v in G), max(v[3] for v in G)]; Z = {}
    for k, l in lb.items():
        rt = [m.x0 for m in ls if abs(m.y0 - l.y0) < 12 and m.x0 > l.x0 + 5]; dn = [m.y0 for m in ls if m.y0 > l.y0 + 12]; up = [m.y0 for m in ls if m.y0 < l.y0 - 12]
        x0, x1 = l.x0 + min(f[0], 0) - 4, l.x0 + f[2] + 14; y0, y1 = l.y0 + f[1] - 10, l.y0 + f[3] + 10
        if f[0] > -5 and rt: x1 = min(x1, min(rt) - 1)
        if dn: y1 = min(y1, max(min(dn) + min(f[1], 0) - 1, l.y0 + f[3]))
        if up: y0 = max(y0, min(max(up) + f[3], l.y0 + f[1]))
        Z[k] = fitz.Rect(x0, y0, x1, y1)
    return d, p, Z, lb, {k: fitz.Rect(l.x0 + f[0], l.y0 + f[1], l.x0 + f[2], l.y0 + f[3]) for k, l in lb.items()}
def longtext(pg):
    """頁上的整行內文（≥9 個中文字，或 ≥25 字元）→ 要遮掉的行框"""
    out = []
    for b in pg.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(c["c"] for s in l["spans"] for c in s["chars"]).strip(); z = [c["bbox"] for s in l["spans"] for c in s["chars"] if c["c"].strip()]
            if z and abs(l["dir"][1]) < .1 and (sum("\u4e00" <= c <= "\u9fff" for c in t) >= 9 or len(t) >= 25): out.append(fitz.Rect(min(c[0] for c in z), min(c[1] for c in z), max(c[2] for c in z), max(c[3] for c in z)))
    return out
def cell(q, a, k, dpi=DPI):
    """一格：遮標號與內文、只留與核心框相連的圖塊"""
    import cv2, numpy as np
    d, p, Z, lb, core = a; pg = doc(d)[p - 1]; r = Z[k] & pg.rect; s = dpi / 72; im = Image.frombytes("RGB", (lambda x: ((x.width, x.height), x.samples))(pg.get_pixmap(clip=r, dpi=dpi, alpha=False))[0], pg.get_pixmap(clip=r, dpi=dpi, alpha=False).samples); g = ImageDraw.Draw(im); C = core[k]
    for w in [*lb.values(), *(t for t in longtext(pg) if t.y1 < C.y0 + 14 and (t.y0 + t.y1) / 2 < C.y0 + 1 or t.y0 > C.y1 - 14 and (t.y0 + t.y1) / 2 > C.y1 - 1)]: g.rectangle([(w.x0 - r.x0) * s - 2, (w.y0 - r.y0) * s - 1, (w.x1 - r.x0) * s + 2, (w.y1 - r.y0) * s + 1], fill="white")
    A = np.array(im); m = (A.min(2) < 200).astype("uint8"); z = int(5 * s) | 1; n, L, S, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((z, z), "uint8"))); H, W = m.shape
    c = [int((C.x0 - r.x0) * s), int((C.y0 - r.y0) * s), int((C.x1 - r.x0) * s), int((C.y1 - r.y0) * s)]
    for i in range(1, n):
        ys, xs = np.where((L == i) & (m > 0))
        if not len(ys): continue
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); e = x0 <= 1 or y0 <= 1 or x1 >= W - 2 or y1 >= H - 2
        ins = ((xs > c[0] - 6) & (xs < c[2] + 6) & (ys > c[1] - 6) & (ys < c[3] + 6)).mean()
        if ins < .3 or (e and (x1 - x0) * (y1 - y0) < .04 * W * H): A[(L == i) & (m > 0) | (cv2.dilate(((L == i) & (m > 0)).astype("uint8"), np.ones((7, 7), "uint8")) > 0) & (L == i)] = 255
    return trim(Image.fromarray(A))
def trim(im, pad=8):
    b = ImageChops.difference(im, Image.new("RGB", im.size, "white")).convert("L").point(lambda v: 255 * (v > 24)).getbbox()
    return im.crop((max(0, b[0] - pad), max(0, b[1] - pad), min(im.width, b[2] + pad), min(im.height, b[3] + pad))) if b else im
def render(d, p, r, white=(), dpi=DPI):
    pg = doc(d)[p - 1]; r = fitz.Rect(r) & pg.rect; x = pg.get_pixmap(clip=r, dpi=dpi, alpha=False); im = Image.frombytes("RGB", (x.width, x.height), x.samples); s = dpi / 72; g = ImageDraw.Draw(im)
    for w in white: g.rectangle([(w[0] - r.x0) * s - 2, (w[1] - r.y0) * s - 1, (w[2] - r.x0) * s + 2, (w[3] - r.y0) * s + 1], fill="white")
    return trim(im)
def rect_cell(q, p, r, dpi=DPI, text=False):
    """人工定框：遮標號，框邊的零碎殘字去掉"""
    d = bank(q)[0]; r = fitz.Rect(r); lb = {i: l for i, (_, l) in enumerate(labels(doc(d)[p - 1])) if l.intersects(r)}
    return cell(q, (d, p, {0: r}, lb, {0: r + (1, 1, -1, -1)}), 0, dpi)
