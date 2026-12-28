#!/usr/bin/env python3
"""同一題的選項圖放大倍率要一致：有的清、有的沒清時，補清其餘選項；做不到就整題都不清。"""
import collections, json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2
from figure_clean import clean
from tag_png_dpi import tag
R = Path(__file__).resolve().parent.parent; C, D, O = R / "out/clean/png", R / "out/redraw/png", R / "out/figs"
def src(f): return D / f if (D / f).is_file() else O / f
def factor(f):
    a, b = cv2.imread(str(src(f))), cv2.imread(str(C / f)); return round(b.shape[1] / a.shape[1])
def go(L):
    have = [f for f in L if (C / f).is_file()]
    if not have: return "無"
    try: k = {factor(f) for f in have}
    except Exception: k = {0}
    new = {}; ok = len(k) == 1 and all(src(f).is_file() for f in L)
    if ok:
        for f in L:
            if f in have: continue
            im = cv2.imread(str(src(f))); b, m = clean(im) if im is not None else (None, None)
            if b is None or m["lost"] > .13 or round(b.shape[1] / im.shape[1]) not in k: ok = False; break
            new[f] = (b, 440 if 2 in k else 220)
    if not ok:
        for f in have: (C / f).unlink(missing_ok=True)
        return "整題不清"
    for f, (b, d) in new.items(): p = C / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(tag(cv2.imencode(".png", b)[1].tobytes(), d))
    return "補清" if new else "一致"
if __name__ == "__main__":
    cv2.setNumThreads(1); G = collections.defaultdict(list)
    for f, v in json.loads((R / "out/figure_quality/refs.json").read_text()).items():
        if v["lv"] == "J" and v["role"] == "opt": G[f.rsplit("_opt", 1)[0] if "_opt" in f else v["q"][0]].append(f)
    with ProcessPoolExecutor(4) as ex: print(collections.Counter(ex.map(go, G.values(), chunksize=20)))
    print("成品", sum(1 for _ in C.rglob("*.png")))
