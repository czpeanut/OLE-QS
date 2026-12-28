#!/usr/bin/env python3
"""找錯圖：辨識附圖裡的文字，與同卷題幹／選項比對，抓「截到鄰題文字、整張都是題目文字」的圖。
  python scripts/figure_leak.py scan <分片 i> <總片數>   → out/figure_quality/ocr_<i>.jsonl（可續跑）
"""
import json, sys, time
from pathlib import Path
import cv2
R = Path(__file__).resolve().parent.parent; Q = R / "out/figure_quality"
if __name__ == "__main__" and sys.argv[1] == "scan":
    cv2.setNumThreads(1)
    from rapidocr_onnxruntime import RapidOCR
    i, n = int(sys.argv[2]), int(sys.argv[3]); lim = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9; t0 = time.time()
    refs = json.loads((Q / "refs.json").read_text()); F = sorted(f for f, v in refs.items() if v["lv"] == "J" and "_埤頭_" not in f); st = {r["f"]: r.get("dirty", 0) for r in map(json.loads, open(Q / "stats.jsonl", encoding="utf-8"))}; F = sorted(F, key=lambda f: -st.get(f, 0))[i::n]   # 掃描感重的先查
    o = Q / f"ocr_{i}.jsonl"; done = {json.loads(l)["f"] for l in open(o, encoding="utf-8")} if o.is_file() else set(); ocr = RapidOCR(intra_op_num_threads=1, inter_op_num_threads=1); op = ocr.text_detector.preprocess_op[0]; op.limit_side_len, op.limit_type = 544, 'max'   # 預設會放大到 736，慢 10 倍
    with open(o, "a", encoding="utf-8") as g:
        for f in F:
            if f in done: continue
            if time.time() - t0 > lim: break
            im = cv2.imread(str(R / "out/figs" / f))
            if im is None: g.write(json.dumps({"f": f, "err": 1}, ensure_ascii=False) + "\n"); continue
            h, w = im.shape[:2]; s = min(1, 544 / max(h, w)); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else im
            H, W = im.shape[:2]; B, _ = ocr.text_detector(im); B = [] if B is None else list(B)
            B = sorted((b for b in B if max(p[0] for p in b) - min(p[0] for p in b) > 4.5 * (max(p[1] for p in b) - min(p[1] for p in b))), key=lambda b: min(p[0] for p in b) - max(p[0] for p in b)); m = len(B); B = B[:7]   # 只認長條文字，取最長 7 條
            C = [im[max(0, int(min(p[1] for p in b))):int(max(p[1] for p in b)) + 1, max(0, int(min(p[0] for p in b))):int(max(p[0] for p in b)) + 1] for b in B]; k = [j for j, c in enumerate(C) if c.size]
            z = ocr.text_recognizer([C[j] for j in k])[0] if k else []; r = [(B[j], *z[q][:2]) for q, j in enumerate(k)]
            T = [[*(round(float(v), 3) for v in (min(p[0] for p in b) / W, min(p[1] for p in b) / H, max(p[0] for p in b) / W, max(p[1] for p in b) / H)), t, round(float(c), 2)] for b, t, c in r or []]
            g.write(json.dumps({"f": f, "w": w, "h": h, "m": m, "t": T}, ensure_ascii=False) + "\n"); g.flush()
if __name__ == "__main__" and sys.argv[1] == "match":   # → out/figure_quality/leak.json
    import re, gzip, collections, glob
    refs = json.loads((Q / "refs.json").read_text()); O = {}
    for p in glob.glob(str(Q / "ocr_*.jsonl")):
        for l in open(p, encoding="utf-8"):
            try: r = json.loads(l); O[r["f"]] = r
            except ValueError: pass
    N = lambda t: re.sub(r"[^\w\u4e00-\u9fff]", "", re.sub(r"\\[a-z]+", "", t or "")).lower(); docs = {f.split("/")[0] for f in O}; T = collections.defaultdict(list)
    for l in gzip.open(R / "data/export/questions.jsonl.gz", "rt", encoding="utf-8"):
        i = l.find('"id":"') + 6; q = l[i:l.index('"', i)]; d = re.sub(r"_s\d+_\w+$", "", q)
        if d in docs: r = json.loads(l); T[d].append((q, N(r["stem"]) + "|" + N(re.sub(r"\s", "", "".join(o["label"] + (o["text"] or "") for o in r["options"]))), N(r.get("group_stem")), r.get("group_id")))
    out = []
    def hit(t, s, g=2):   # 辨識會混簡體與錯字：用 2 字組覆蓋率
        k = [t[j:j + g] for j in range(len(t) - g + 1)]; return sum(x in s for x in k) / len(k) if k else 0
    for f, r in O.items():
        if not r.get("t"): continue
        L = T.get(f.split("/")[0], []); own = set(refs[f]["q"]); gid = {x[3] for x in L if x[0] in own and x[3]}; own |= {x[0] for x in L if x[3] in gid}; a = 0; H = []
        for x0, y0, x1, y1, t, c in r["t"]:
            t = N(t)
            if len(t) < 7 or c < .55 or sum("\u4e00" <= z <= "\u9fff" for z in t) < 4 and len(t) < 14: continue
            b = max(((hit(t, s), q in own, q) for q, s, _, _ in L), default=(0, 0, "")); mine = max((hit(t, s + (g or "")) for q, s, g, _ in L if q in own), default=0)
            if b[0] < .6: continue
            k = "other" if b[0] > mine + .2 else "stem" if (y0 < .12 or y1 > .88) and not b[0] < mine - .01 else "in"
            if k != "in": a += (x1 - x0) * (y1 - y0)
            H.append([x0, y0, x1, y1, t, b[2].split("_", 5)[-1], k])
        H = [h for h in H if h[6] != "in"]
        # 選項標號：圖內出現 (A)(B) 等
        lab = [t[4] for t in r["t"] if re.match(r"^[\(（]?[A-E][\)）]", t[4])]
        if H: out.append({"f": f, "a": round(a, 3), "n": len(H), "hits": H, "lab": len(lab)})
    out.sort(key=lambda x: -x["a"]); (Q / "leak.json").write_text(json.dumps(out, ensure_ascii=False)); print("掃描", len(O), "命中", len(out), "面積>8%", sum(x["a"] > .08 for x in out))
