#!/usr/bin/env python3
"""附圖全面檢查。
  python scripts/figure_audit.py scan     # 從匯出快照列出所有附圖，下載並計算影像特徵 → out/figure_audit/stats.jsonl（可續跑）
  python scripts/figure_audit.py flag     # 依規則標出可疑附圖 → out/figure_audit/flags.jsonl、縮圖拼板 sheets/*.png
"""
import collections, concurrent.futures as cf, glob, gzip, hashlib, io, json, re, sys, urllib.request
from pathlib import Path

import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from junior_review_tool import env  # noqa: E402

R = Path(__file__).resolve().parent.parent
OUT = R / "out/figure_audit"
OUT.mkdir(parents=True, exist_ok=True)
FIG = re.compile(r"附圖|如圖|下圖|右圖|左圖|上圖|圖[一二三四五六七八九十\d（(甲乙丙丁]|如表|下表|附表|右表|示意圖|圖中|圖示|圖表|地圖|照片|漫畫|海報|統計圖")


def inventory():
    crops = {}
    for f in glob.glob(str(R / "data/bank/*.yaml")) + glob.glob(str(R / "data/high_school/bank/*.yaml")):
        d = yaml.safe_load(open(f, encoding="utf-8"))
        def take(a):
            c = (a or {}).get("crop") or {}
            r = c.get("rect")
            if a and a.get("file") and r and len(r) == 4:
                crops[a["file"]] = (round(r[2] - r[0], 1), round(r[3] - r[1], 1))
        for q in d.get("questions", []):
            for a in q.get("assets") or []:
                take(a)
            for o in q.get("options") or []:
                take(o.get("asset"))
        for a in (d.get("document") or {}).get("shared_assets") or d.get("shared_assets") or []:
            take(a)
    refs = collections.defaultdict(list)
    for f in ("data/export/questions.jsonl.gz", "data/export_senior/questions.jsonl.gz"):
        for l in gzip.open(R / f, "rt", encoding="utf-8"):
            q = json.loads(l)
            if q["status"] == "rejected":
                continue
            txt = q["stem"] + (q.get("group_stem") or "")
            ctx = {"q": q["id"], "fig": bool(FIG.search(txt)), "t": q["type"], "nopt": len(q["options"]),
                   "otext": sum(1 for o in q["options"] if o["text"].strip()), "s": q["stem"][:80]}
            for a in q["images"]:
                refs[a["file"]].append({**ctx, "role": "stem", "key": a["key"]})
            for o in q["options"]:
                if o.get("image"):
                    refs[o["image"]].append({**ctx, "role": "opt", "key": o["label"], "ot": o["text"]})
            for a in q["shared_images"]:
                refs[a["file"]].append({**ctx, "role": "shared", "key": a["key"]})
    return refs, crops


def feats(img):
    g = img.convert("L")
    w, h = g.size
    sm = g.resize((max(1, w // 2), max(1, h // 2))) if w * h > 400000 else g
    px = sm.load(); W, H = sm.size
    ink = sum(1 for y in range(H) for x in range(W) if px[x, y] < 128) / (W * H)
    bb = sm.point(lambda v: 255 if v < 128 else 0).getbbox()
    tr, rows = [], 0
    if bb:
        x0, y0, x1, y1 = bb
        for y in range(y0, y1, max(1, (y1 - y0) // 40)):
            t = sum(1 for x in range(x0 + 1, x1) if (px[x, y] < 128) != (px[x - 1, y] < 128))
            tr.append(t)
    mean = sum(tr) / len(tr) if tr else 0
    cv = (sum((t - mean) ** 2 for t in tr) / len(tr)) ** .5 / mean if mean else 0
    bink = 0
    if bb:
        x0, y0, x1, y1 = bb
        cnt = sum(1 for y in range(y0, y1) for x in range(x0, x1) if px[x, y] < 128)
        bink = cnt / max(1, (x1 - x0) * (y1 - y0))
    return {"w": w, "h": h, "ink": round(ink, 4), "bink": round(bink, 3), "trm": round(mean, 1), "trcv": round(cv, 2),
            "bb": [round((bb[2] - bb[0]) / W, 2), round((bb[3] - bb[1]) / H, 2)] if bb else [0, 0]}


def scan():
    cache = OUT / "inventory.json"
    if cache.is_file():
        refs, crops = json.loads(cache.read_text(encoding="utf-8"))
        crops = {k: tuple(v) for k, v in crops.items()}
    else:
        refs, crops = inventory()
        cache.write_text(json.dumps([refs, crops], ensure_ascii=False), encoding="utf-8")
    done = set()
    sf = OUT / "stats.jsonl"
    if sf.is_file():
        done = {json.loads(l)["f"] for l in open(sf, encoding="utf-8")}
    url, key = env()
    todo = [f for f in refs if f not in done]
    print(f"附圖 {len(refs):,}，待掃 {len(todo):,}", flush=True)

    def one(f):
        h = hashlib.sha1(f.encode()).hexdigest()
        rq = urllib.request.Request(f"{url}/storage/v1/object/authenticated/assets/{h[:2]}/{h[2:26]}.png",
                                    headers={"apikey": key, "Authorization": f"Bearer {key}"})
        for a in range(4):
            try:
                b = urllib.request.urlopen(rq, timeout=60).read()
                return {"f": f, **feats(Image.open(io.BytesIO(b))), "crop": crops.get(f)}
            except urllib.error.HTTPError as e:
                if e.code in (400, 404):
                    return {"f": f, "err": e.code, "crop": crops.get(f)}
            except Exception:
                pass
        return {"f": f, "err": "fail", "crop": crops.get(f)}
    with open(sf, "a", encoding="utf-8") as out, cf.ThreadPoolExecutor(24) as ex:
        for i, r in enumerate(ex.map(one, todo), 1):
            out.write(json.dumps(r, ensure_ascii=False) + "\n")
            if i % 2000 == 0:
                out.flush(); print(i, flush=True)
    (OUT / "refs.json").write_text(json.dumps(refs, ensure_ascii=False), encoding="utf-8")
    print("SCAN_DONE", flush=True)


if __name__ == "__main__":
    {"scan": scan}[sys.argv[1]]()
