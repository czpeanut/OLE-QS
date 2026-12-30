#!/usr/bin/env python3
"""解除附圖連結（資料庫 asset 列＋快照），備份於 docs/agent/<清單名>_ROLLBACK.json
  python scripts/unlink_assets.py <清單.json＝[檔名…]>"""
import gzip, json, re, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from junior_review_tool import rows
from junior_apply_review import req
R = Path(__file__).resolve().parent.parent; P = Path(sys.argv[1]); F = set(json.loads(P.read_text())); B = P.with_name(P.stem + "_ROLLBACK.json")
q = lambda f: '"' + f + '"'
D = [r for f in sorted(F) for r in rows("asset", "*", {"file": f"eq.{f}"})]; print("asset 列", len(D), "／", len(F), "缺", F - {r["file"] for r in D})
if not B.exists(): B.write_text(json.dumps(D, ensure_ascii=False, indent=0))
for r in D: req("DELETE", "/rest/v1/asset", None, {"id": f"eq.{r['id']}"})
S = R / "data/export/questions.jsonl.gz"; out = []; n = 0
for l in gzip.open(S, "rt", encoding="utf-8"):
    if any(f in l for f in F) if any(f.split("/")[0] in l[:90] for f in F) else False:
        d = json.loads(l); a = 0
        for k in ("images", "shared_images"):
            v = [x for x in d[k] or [] if (x if isinstance(x, str) else x["file"]) not in F]; a += len(v) != len(d[k] or []); d[k] = v if d[k] is not None else None
        if a: n += 1; l = json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n"
    out.append(l)
with open(S, "wb") as h, gzip.GzipFile(fileobj=h, mode="wb", mtime=0, filename="") as g: g.write("".join(out).encode())
print("快照", n, len(out))
