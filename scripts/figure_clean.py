#!/usr/bin/env python3
"""低質感附圖的溫和清理：白底、去掃描雜點、去貼邊殘渣、放大後收緊筆畫邊緣。保留灰階填色；照片與彩圖不處理。
clean(BGR) → (灰階圖 或 None, 說明)。None＝不該處理或檢查不過（墨水遺失／增生超標）。
"""
import cv2, numpy as np


def levels(g, lo, hi): return np.clip((g.astype(np.float32) - lo) / max(1, hi - lo) * 255, 0, 255).astype(np.uint8)


def drop_edge(g, thr):
    """貼邊殘渣：細長邊線、孤立的括號或小碎塊。附近（8px 內）還有其他墨水的視為圖的一部分，不動"""
    h, w = g.shape; ink = (g < thr).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8); out, k = g.copy(), 0
    for i in range(1, n):
        x, y, cw, ch, a = st[i]; lr, tb = x <= 1 or x + cw >= w - 1, y <= 1 or y + ch >= h - 1
        if not (lr or tb) or cw * ch > .012 * w * h and min(cw, ch) > 5: continue
        flat = (lr and cw <= 4 and ch > .15 * h) or (tb and ch <= 4 and cw > .15 * w); frag = (lr and cw <= 14 and ch <= 40) or (tb and ch <= 6)
        if not (flat or frag): continue
        if not flat:
            r = 8; s = lab[max(0, y - r):y + ch + r, max(0, x - r):x + cw + r]
            if ((s != 0) & (s != i)).any(): continue
        m = cv2.dilate((lab == i).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; out[m & ((lab == i) | (lab == 0))] = 255; k += 1
    return out, k


def despeck(g, thr):
    """孤立小點：面積極小、周圍沒有其他墨水"""
    ink = (g < thr).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    if n < 2: return g, 0
    m = max(2, int(g.size / 60000)); small = np.isin(lab, 1 + np.where(st[1:, 4] <= m)[0]); big = (ink > 0) & ~small
    near = cv2.dilate(big.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; dens = cv2.boxFilter(small.astype(np.float32), -1, (25, 25))
    k = small & ~near & (dens < .012); out = g.copy(); out[cv2.dilate(k.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 255
    return out, int(k.sum())


def clean(im, up=2):
    c = im if im.ndim == 3 else cv2.cvtColor(im, cv2.COLOR_GRAY2BGR); g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY); h, w = g.shape
    d = c.max(2).astype(int) - c.min(2)
    if float((d > 14).mean()) > .006: return None, "彩色"
    hist = np.bincount(g.ravel(), minlength=256); sm = np.convolve(hist, np.ones(7), "same") / g.size
    top = [v for v in range(200, 256) if sm[v] > .06 and sm[v] >= sm[max(0, v - 6):v + 7].max()]; bg = top[-1] if top else 0   # 最亮的主要色階＝紙；灰色填色不可當底
    if bg < 225: return None, "深底"
    if ((g > 90) & (g < bg - 45)).mean() > .45: return None, "照片"
    p = int(np.percentile(g[g < bg - 50], 5)) if (g < bg - 50).sum() > 30 else 0
    a = cv2.fastNlMeansDenoising(g, None, 7, 5, 11) if g[g > bg - 30].std() > 3.5 else g
    a = levels(a, min(p, 110), bg - 4 if bg > 250 else bg - 6); thr = 170
    a, k1 = despeck(a, 200); a, k2 = drop_edge(a, thr)
    if max(h, w) < 1000:
        b = cv2.resize(a, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC); s = cv2.GaussianBlur(b, (0, 0), 1.6); b = np.clip(b.astype(np.float32) * 1.9 - s.astype(np.float32) * .9, 0, 255).astype(np.uint8)
    else: b = a
    # 檢查：原圖筆畫在成品要還在；成品不可多出筆畫
    q = cv2.resize(b, (w, h), interpolation=cv2.INTER_AREA); i0, i1 = g < bg - 80, q < 185; K = np.ones((3, 3), np.uint8)
    lost = (i0 & ~(cv2.dilate(i1.astype(np.uint8), K) > 0)).sum() / max(1, i0.sum()); add = (i1 & ~(cv2.dilate((g < bg - 25).astype(np.uint8), K) > 0)).sum() / max(1, i1.sum())
    f0, f1 = (g < bg - 14).mean(), (q < 246).mean()   # 淡灰填色保留率
    noise = float(g[g > bg - 25].std())
    return b, dict(fill=round(float(f1 / max(f0, 1e-4)), 2), noise=round(noise, 2), lost=round(float(lost), 4), add=round(float(add), 4), dot=k1, edge=int(k2), bg=bg, p=p)


if __name__ == "__main__":   # python scripts/figure_clean.py <分片> <總片數> [秒數]：全量量測 → out/figure_quality/clean_<i>.jsonl
    import json, sys, time; from pathlib import Path
    R = Path(__file__).resolve().parent.parent; Q = R / "out/figure_quality"; i, n = int(sys.argv[1]), int(sys.argv[2]); T0, lim = time.time(), float(sys.argv[3]) if len(sys.argv) > 3 else 1e9; cv2.setNumThreads(1); from tag_png_dpi import tag
    st = {r["f"]: r for r in map(json.loads, open(Q / "stats.jsonl", encoding="utf-8")) if "err" not in r}; J = json.loads((Q / "refs.json").read_text())
    red = json.loads((R / "docs/agent/FIGURE_REDRAW.json").read_text()); red = {f for m, L in red.items() if not m.startswith(("line_", "edge_")) for f in L}
    F = sorted((f for f, v in J.items() if v["lv"] == "J" and f in st and f not in red and st[f]["sat"] < .02), key=lambda f: -st[f]["blur"] - st[f]["bgn"] / 2)[i::n]; o = Q / f"clean_{i}.jsonl"; done = {json.loads(l)["f"] for l in open(o, encoding="utf-8")} if o.is_file() else set()
    with open(o, "a", encoding="utf-8") as h:
        for f in F:
            if f in done: continue
            if time.time() - T0 > lim: break
            p = R / "out/redraw/png" / f; p = p if p.is_file() else R / "out/figs" / f; im = cv2.imread(str(p))
            if im is None: continue
            b, m = clean(im); r = {"f": f, "w": im.shape[1], "h": im.shape[0], "blur": st[f]["blur"], **(m if b is not None else {"skip": m})}
            if b is not None:   # 有明顯瑕疵才出成品
                r["use"] = bool(m["lost"] < (.13 if m["edge"] else .03) and m["add"] < .02 and .9 < m["fill"] and (st[f]["blur"] >= 2.8 or m["p"] >= 70 or m["edge"] or m["dot"] >= 15 or m["bg"] < 246 or max(im.shape[:2]) <= 300))
                if r["use"]: q = R / "out/clean/png" / f; q.parent.mkdir(parents=True, exist_ok=True); q.write_bytes(tag(cv2.imencode(".png", b, [cv2.IMWRITE_PNG_COMPRESSION, 6])[1].tobytes(), 440 if b.shape[1] > im.shape[1] else 220))
            h.write(json.dumps(r, ensure_ascii=False) + "\n"); h.flush()
