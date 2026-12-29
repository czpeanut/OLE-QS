#!/usr/bin/env python3
"""把誤用同一共用圖鍵的題組拆開（資料庫＋快照）；規格 [{doc, sec, nums:[起,訖], key, file}]
  python scripts/split_shared_group.py docs/agent/SPLIT_GROUPS_1.json"""
import gzip, json, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from junior_review_tool import rows
from junior_apply_review import req
R = Path(__file__).resolve().parent.parent; L = json.loads(Path(sys.argv[1]).read_text()); X = {}
for g in L:
    ids = [f"{g['doc']}_s{g['sec']}_{n}" for n in range(g["nums"][0], g["nums"][1] + 1)]
    if not rows("asset", "id", {"document_id": f"eq.{g['doc']}", "key": f"eq.{g['key']}"}):
        req("POST", "/rest/v1/asset", {"document_id": g["doc"], "key": g["key"], "label": "題組附圖", "kind": "figure", "scope": "shared", "file": g["file"], "used_by": ids, "pending": False})
    for q in ids: req("PATCH", "/rest/v1/question", {"shared_asset_key": g["key"], "parent_id": ids[0]}, {"id": f"eq.{q}"}); X[q] = (g, ids)
    for a in rows("asset", "id,key,used_by", {"document_id": f"eq.{g['doc']}", "scope": "eq.shared"}):
        if a["key"] != g["key"] and set(a["used_by"] or []) & set(ids): req("PATCH", "/rest/v1/asset", {"used_by": [q for q in a["used_by"] if q not in ids]}, {"id": f"eq.{a['id']}"})
S = R / "data/export/questions.jsonl.gz"; out = []; n = 0; D = [json.loads(l) if any(g["doc"] in l[:80] for g in L) else l for l in gzip.open(S, "rt", encoding="utf-8")]
for d in D:
    if isinstance(d, dict):
        if d["id"] in X: g, ids = X[d["id"]]; d.update(group_id=ids[0], group_size=len(ids), shared_images=[{"key": g["key"], "label": "題組附圖", "file": g["file"]}]); n += 1
C = {}
for d in D:
    if isinstance(d, dict) and d["group_id"]: C[d["group_id"]] = C.get(d["group_id"], 0) + 1
for d in D:
    if isinstance(d, dict):
        if d["group_id"]: d["group_size"] = C[d["group_id"]]
        d = json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n"
    out.append(d)
with open(S, "wb") as h, gzip.GzipFile(fileobj=h, mode="wb", mtime=0, filename="") as z: z.write("".join(out).encode())
print("題", n, "總", len(out))
