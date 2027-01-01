#!/usr/bin/env python3
"""粗糙附圖批次處理：COARSE_FIGURES.json 的 recut（原卷 360 dpi 重裁）與 polish（自動精修）→ out/redraw/png、out/figure_quality/coarse_run.jsonl
  python scripts/coarse_run.py <recut|polish> <分片> <總片數>；底圖為 out/figs（當時線上版，雲端另有 backup/ 備份）"""
import json, os, sys, zlib
import cv2, numpy as np
from source_upgrade import R, up, png, dpi_of
from figure_polish import polish
from tag_png_dpi import tag
m, i, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); Q = R / "out/figure_quality"; O = json.loads((R / "docs/agent/COARSE_FIGURES.json").read_text())
L = sorted(O[m]); D = sorted({f.split("/")[0] for f in L}); D = set(D[i::n]); P = Q / f"run_{m}_{i}.jsonl"; done = {json.loads(l)["f"] for l in open(P, encoding="utf-8")} if P.is_file() else set()
def diff(a, b):
    """前後差異：縮到同大小、模糊後的最大局部亮度差（抓不見的筆畫、變黑的區塊）"""
    h, w = a.shape[:2]; k = min(1, 500 / max(h, w)); s = (max(8, int(w * k)), max(8, int(h * k))); A, B = (cv2.GaussianBlur(cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), s, interpolation=cv2.INTER_AREA).astype("f"), (0, 0), 2.5) for x in (a, b)); d = np.abs(A - B); return float(np.percentile(d, 99.7)), float(d.mean())
with open(P, "a", encoding="utf-8") as h:
    for f in L:
        if f in done or f.split("/")[0] not in D: continue
        r = {"f": f}
        try:
            a = png(f); d0 = dpi_of(f)
            if d0 >= 290: r["skip"] = "已高解析"
            elif m == "recut":
                u = up(f)
                if not u or u["sim"] < .97 or u["err"] > 40 or u["lost"] > .004: r["skip"] = f"定位不穩 {u and (u['sim'], u['err'])}"
                else: o, d, r = u["im"], 360, {**r, **{k: v for k, v in u.items() if k != "im"}}
            else:
                u = polish(a, d0)
                if not u or u[2]["lost"] > .004: r["skip"] = "彩色或灰階填色" if not u else "筆畫流失"
                else: o, d, r = u[0], u[1], {**r, **u[2]}
            if "skip" not in r:
                b = o[4 * d // d0:-4 * d // d0, 4 * d // d0:-4 * d // d0] if m == "polish" else o; r["dmax"], r["dmean"] = (round(v, 1) for v in diff(a, b)); g = (o.max(2).astype(int) - o.min(2)).max() < 14; ok, e = cv2.imencode(".png", o[:, :, 0] if g else o, [cv2.IMWRITE_PNG_COMPRESSION, 9]); p = R / "out/redraw/png" / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(tag(e.tobytes(), d)); r["kb"] = len(e) // 1024
        except Exception as x: r["skip"] = repr(x)[:80]
        h.write(json.dumps(r, ensure_ascii=False) + "\n")
