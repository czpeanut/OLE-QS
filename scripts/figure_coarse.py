#!/usr/bin/env python3
"""粗糙附圖清單 → docs/agent/COARSE_FIGURES.json {類別:[檔名]}；由 grain.json＋survey_*.jsonl＋stats.jsonl 判定
類別：recut 原卷較清楚，重裁；polish 黑白線稿，自動精修；color 彩圖或照片（不自動處理）；tone 大片灰階（重繪候選）"""
import glob, json, sys; from multiprocessing import Pool; from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parent.parent; Q = R / "out/figure_quality"; cv2.setNumThreads(1)
def kind(f):
    im = cv2.imread(str(R / "out/figs" / f)); s = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[:, :, 1]; g = cv2.medianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), 5)
    if (s > 45).mean() > .01: return f, "color"
    mid = ((g > 60) & (g < 225)); e = cv2.morphologyEx(g, cv2.MORPH_GRADIENT, np.ones((3, 3), "uint8")); return f, ("tone" if (mid & (e > 14)).mean() > .16 else "line")
if __name__ == "__main__":
    J = lambda p: {r["f"]: r for q in glob.glob(str(Q / p)) for r in map(json.loads, open(q, encoding="utf-8"))}
    G, V, T = json.loads((Q / "grain.json").read_text()), J("survey_*.jsonl"), J("stats.jsonl"); L = {}
    for f, g in G.items():
        v, t = V.get(f, {}), T[f]; w = []
        if g["iso"] > 8: w.append("雜點")
        if g["nz"] > 2.2: w.append("底噪")
        if g["sharp"] < 95: w.append("糊")
        if t["bg"] < 243: w.append("灰底")
        if v.get("scan"): w.append("掃描")
        if w: L[f] = w
    K = dict(Pool(4).imap_unordered(kind, list(L), 64)); O = {"recut": [], "polish": [], "tone": [], "color": []}
    for f, w in sorted(L.items()):
        v = V.get(f, {}); good = v.get("sim", 0) > .9 and (v.get("eff") is None or v["eff"] >= 240) and not v.get("scan"); O["recut" if good else {"line": "polish"}.get(K[f], K[f])].append(f)
    (R / "docs/agent/COARSE_FIGURES.json").write_text(json.dumps(O, ensure_ascii=False, indent=0)); import collections
    print(len(L), {k: len(v) for k, v in O.items()}, collections.Counter(x for w in L.values() for x in w))
