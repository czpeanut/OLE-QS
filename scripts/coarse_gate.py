#!/usr/bin/env python3
"""批次精修結果把關 → scripts/redraw/coarse_polish.json、coarse_recut.json（可上傳清單）；不通過的列入 out/figure_quality/coarse_rest.json"""
import glob, json; from multiprocessing import Pool
import cv2, numpy as np; from source_upgrade import R
def tint(f): s = cv2.cvtColor(cv2.imread(str(R / "out/figs" / f)), cv2.COLOR_BGR2HSV); return f, float(((s[:, :, 1] > 40) & (s[:, :, 2] > 40)).mean()), float(((s[:, :, 1] > 22) & (s[:, :, 2] < 235)).mean())
if __name__ == "__main__":
    rest = []
    for m in ("polish", "recut"):
        X = {}
        for p in glob.glob(str(R / f"out/figure_quality/run_{m}_*.jsonl")):
            for l in open(p, encoding="utf-8"): r = json.loads(l); X[r["f"]] = r
        K = [r for r in X.values() if "skip" not in r]; T = {f: (a, b) for f, a, b in Pool(4).imap_unordered(tint, [r["f"] for r in K], 32)} if m == "polish" else {}
        ok = [r["f"] for r in K if (m == "recut") or (r.get("flat") or r["dmax"] <= 27) and T[r["f"]][0] < .0006 and (T[r["f"]][1] < .03 or r.get("flat"))]
        rest += [r["f"] for r in X.values() if r["f"] not in set(ok) and "高解析" not in r.get("skip", "")]; (R / f"scripts/redraw/coarse_{m}.json").write_text(json.dumps(sorted(ok), ensure_ascii=False, indent=0)); print(m, len(X), "可處理", len(K), "通過", len(ok))
    (R / "out/figure_quality/coarse_rest.json").write_text(json.dumps(rest, ensure_ascii=False)); print("未通過", len(rest))
