#!/usr/bin/env python3
"""精修圖補點：figure_polish 誤清的點線（等距成列）、灰底上的點，由精修前原圖補回；成片的網點底紋不補。
  python scripts/figure_dots.py   # 讀 coarse_polish.json（扣除後來重繪、重裁者），寫 coarse_dots.json 與 out/redraw/png"""
import glob, io, json, shutil
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
from PIL import Image
R = Path(__file__).resolve().parent.parent; A, B, K = R / "out/figs", R / "out/redraw/png", R / "out/polish_v1"
def todo():
    later = {f for p in glob.glob(str(R / "scripts/redraw/redo_*_files.json")) for f in json.load(open(p)).values()} | set(json.loads((R / "scripts/redraw/coarse_recut.json").read_text()))
    return [f for f in json.loads((R / "scripts/redraw/coarse_polish.json").read_text()) if f not in later]
def lost(a, b):
    """a 原圖、b 精修圖（已縮回原尺寸）；回傳要補回的點遮罩與數量"""
    bg = cv2.medianBlur(a, 21).astype(int); bb = cv2.medianBlur(b, 21).astype(int); m = ((bg - a.astype(int)) > 60).astype("uint8"); n, lb, st, ce = cv2.connectedComponentsWithStats(m, connectivity=8); P = []
    for i in range(1, n):
        x, y, w, h, s = st[i]
        if s < 2 or max(w, h) > 16: continue
        ca = int((bg[y:y + h, x:x + w] - a[y:y + h, x:x + w]).max()); q = (slice(max(0, y - 1), y + h + 1), slice(max(0, x - 1), x + w + 1)); cb = int(bb[q].max()) - int(b[q].min()); cx, cy = ce[i]; g, f = bg[int(cy), int(cx)], bb[int(cy), int(cx)]
        P.append((i, cx, cy, s, cb < .5 * ca, g, f < g - 8))
    L = [p for p in P if p[4] and not p[6]]
    if not L: return None, 0
    X = np.array([(p[1], p[2], p[3]) for p in P], "f"); keep = []
    def has(x, y, s): d = np.abs(X[:, 0] - x) + np.abs(X[:, 1] - y); return bool(((d < 2.6) & (X[:, 2] > .35 * s) & (X[:, 2] < 2.8 * s)).any())
    if len(P) > 6000: return None, 0
    for i, x, y, s, _, g, _ in L:
        d = np.hypot(X[:, 0] - x, X[:, 1] - y); ok = False; c = X[d < 15, :2]
        if len(c) >= 7:   # 鄰點呈面狀分布＝網點底紋，不補；呈線狀才是點線
            e = np.linalg.eigvalsh(np.cov(c.T))
            if e[0] > .1 * e[1]: continue
        if g < 245: keep.append(i); continue
        for j in np.where((d > 2.5) & (d < 30) & (X[:, 2] > .35 * s) & (X[:, 2] < 2.8 * s))[0]:
            dx, dy = X[j, 0] - x, X[j, 1] - y
            if (has(x - dx, y - dy, s) and (has(x + 2 * dx, y + 2 * dy, s) or has(x - 2 * dx, y - 2 * dy, s))) or (has(x + 2 * dx, y + 2 * dy, s) and has(x + 3 * dx, y + 3 * dy, s)) or (d[j] < 16 and has(x - dx, y - dy, s) and abs(dy) < 1.2): ok = True; break
        if ok: keep.append(i)
    if not keep: return None, 0
    v = np.zeros(n, bool); v[keep] = True; return cv2.dilate(v[lb].astype("uint8"), np.ones((3, 3), "uint8")), len(keep)
def go(f):
    from tag_png_dpi import tag
    k = K / f
    if not k.is_file(): k.parent.mkdir(parents=True, exist_ok=True); shutil.copy(B / f, k)
    a = cv2.imread(str(A / f), 0); b = cv2.imread(str(k), 0); H, W = a.shape; h, w = b.shape; s = cv2.resize(b, (W + 8, H + 8), interpolation=cv2.INTER_AREA)[4:-4, 4:-4]
    m, n = lost(a, s)
    if not n: shutil.copy(k, B / f); return f, 0
    c = np.clip(cv2.medianBlur(a, 21).astype("f") - a, 0, 255) * m; c = cv2.resize(cv2.copyMakeBorder(c, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=0), (w, h), interpolation=cv2.INTER_CUBIC); base = np.maximum(cv2.medianBlur(b, 21), b).astype("f"); o = np.where(c > 12, np.minimum(b, base - c * 1.15), b)
    t = io.BytesIO(); g = Image.open(k); Image.fromarray(np.clip(o, 0, 255).astype("uint8")).save(t, "PNG", compress_level=7); (B / f).write_bytes(tag(t.getvalue(), round(g.info.get("dpi", (440,))[0]))); return f, n
if __name__ == "__main__":
    with Pool(4) as P: r = P.map(go, todo(), chunksize=40)
    D = {f: n for f, n in r if n}; (R / "scripts/redraw/coarse_dots.json").write_text(json.dumps(D, ensure_ascii=False, indent=0) + "\n"); print("查", len(r), "補", len(D))
