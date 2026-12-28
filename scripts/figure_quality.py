#!/usr/bin/env python3
"""附圖質感量測（全部線上附圖）。可續跑：已量過的檔跳過。
  python scripts/figure_quality.py scan [秒數]   # 下載到 out/figs/ 並量測 → out/figure_quality/stats.jsonl
量測值：
  bg 底色亮度（最常見的亮區）、bgn 底色雜訊（標準差）、dirty 非純白底比例、mid 中間灰比例、sat 彩度、
  blur 筆畫邊緣寬（px，越大越糊）、up 放大痕跡、edge 四邊緊貼的墨水比例、ink 墨水比例、dh 感知雜湊（找重複圖）
"""
import concurrent.futures as cf, gzip, io, json, sys, threading, time
from pathlib import Path

import cv2
import numpy as np
import requests

cv2.setNumThreads(1)

sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apps.api.storage import storage_key  # noqa: E402
from senior_upload import env  # noqa: E402

R = Path(__file__).resolve().parent.parent
OUT, CACHE = R / "out/figure_quality", R / "out/figs"
OUT.mkdir(parents=True, exist_ok=True)


def files():
    f = OUT / "refs.json"
    if f.is_file():
        return json.loads(f.read_text())
    refs = {}
    for p, lv in (("data/export/questions.jsonl.gz", "J"), ("data/export_senior/questions.jsonl.gz", "S")):
        for l in gzip.open(R / p, "rt", encoding="utf-8"):
            r = json.loads(l)
            if r["status"] != "reviewed":
                continue
            for role, x in [("stem", a["file"]) for a in r["images"]] + [("shared", a["file"]) for a in r["shared_images"]] + \
                    [("opt", o["image"]) for o in r["options"] if o["image"]]:
                e = refs.setdefault(x, {"lv": lv, "subj": r["sub_subject"] or r["subject"], "role": role, "q": []})
                if len(e["q"]) < 8:
                    e["q"].append(r["id"])
    f.write_text(json.dumps(refs, ensure_ascii=False))
    return refs


def measure(b):
    im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_UNCHANGED)
    if im is None:
        return {"err": "decode"}
    if im.ndim == 3 and im.shape[2] == 4:
        a = im[:, :, 3:].astype(np.float32) / 255
        im = (im[:, :, :3] * a + 255 * (1 - a)).astype(np.uint8)
    if im.dtype != np.uint8:
        im = (im / 256).astype(np.uint8)
    c = im if im.ndim == 3 else cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY)
    h, w = g.shape
    hist = np.bincount(g.ravel(), minlength=256)
    bg = int(np.argmax(np.convolve(hist, np.ones(5), "same")[128:]) + 128)
    near = g[(g > bg - 25)]
    lo = int(np.percentile(g, 1))
    thr = (bg + lo) / 2
    ink = g < thr
    gx = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=1)); gy = np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=1))
    grad = np.maximum(gx, gy) / 2
    e = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    k = np.ones((3, 3), np.uint8)
    peak = cv2.dilate(grad, k)[e]
    blur = float((bg - lo) / max(1.0, np.median(peak))) if e.any() else 0
    sat = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)[:, :, 1]
    small = cv2.resize(g, (17, 16), interpolation=cv2.INTER_AREA)
    dh = "".join("%02x" % x for x in np.packbits(small[:, 1:] > small[:, :-1]))
    b3 = [ink[:3].mean(), ink[-3:].mean(), ink[:, :3].mean(), ink[:, -3:].mean()] if min(h, w) > 8 else [0] * 4
    return {"w": w, "h": h, "bg": bg, "bgn": round(float(near.std()), 2), "lo": lo,
            "dirty": round(float(((g < 250) & (g > thr)).mean()), 4), "mid": round(float(((g > lo + 30) & (g < bg - 30)).mean()), 4),
            "sat": round(float((sat > 60).mean()), 4), "blur": round(blur, 2), "edge": [round(float(x), 3) for x in b3],
            "ink": round(float(ink.mean()), 4), "dh": dh, "kb": len(b) // 1024}


def main():
    limit = float(sys.argv[2]) if len(sys.argv) > 2 else 1e9
    refs = files()
    st = OUT / "stats.jsonl"
    done = {json.loads(l)["f"] for l in open(st, encoding="utf-8")} if st.is_file() else set()
    todo = [f for f in refs if f not in done]
    base, h = env(); t0 = time.time(); loc = threading.local()
    print(f"全部 {len(refs)}、已量 {len(done)}、待量 {len(todo)}", flush=True)

    def one(f):
        if time.time() - t0 > limit:
            return None
        p = CACHE / f
        try:
            if p.is_file():
                b = p.read_bytes()
            else:
                s = getattr(loc, "s", None) or requests.Session(); loc.s = s
                r = s.get(f"{base}/storage/v1/object/assets/{storage_key(f)}", headers=h, timeout=60)
                if not r.ok:
                    return {"f": f, "err": r.status_code}
                b = r.content
                p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
            return {"f": f, **measure(b)}
        except requests.RequestException:
            return None
        except Exception as ex:  # noqa: BLE001
            return {"f": f, "err": str(ex)[:80]}
    n = 0
    with open(st, "a", encoding="utf-8") as o, cf.ThreadPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 40) as ex:
        for r in ex.map(one, todo, chunksize=1):
            if r:
                o.write(json.dumps(r, ensure_ascii=False) + "\n"); n += 1
                if n % 2000 == 0:
                    o.flush(); print(n, f"{time.time() - t0:.0f}s", flush=True)
    print("本次", n, f"{time.time() - t0:.0f}s")


main()
