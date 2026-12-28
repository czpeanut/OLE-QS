#!/usr/bin/env python3
"""高中英語的單元與題型併進網站靜態資料（senior.json、patterns.json；題數用 original_upload.py web-counts）。可重跑。
  OLEQS_ORIG_DB=out/orig_en1.db python scripts/build_web_senior_english.py"""
import json, os, sqlite3
from pathlib import Path
import yaml
R = Path(__file__).resolve().parent.parent; W = R / "web/lib/data"
con = sqlite3.connect(f"file:{os.environ['OLEQS_ORIG_DB']}?mode=ro", uri=True)
n = dict(con.execute("select value, count(*) from tag where axis='pattern' group by 1").fetchall())
cur = yaml.safe_load((R / "data/curriculum/senior.yaml").read_text(encoding="utf-8"))["subjects"]["英語"]
s = json.loads((W / "senior.json").read_text(encoding="utf-8"))
s["英語"] = {"英語": [{"code": u["code"], "title": u["title"], "book": b["book"], "chapter": None} for b in cur for u in b["units"]]}
(W / "senior.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
p = json.loads((W / "patterns.json").read_text(encoding="utf-8"))
for f in sorted((R / "data/curriculum/senior_patterns/英語").glob("*.yaml")):
    c = yaml.safe_load(f.read_text(encoding="utf-8")); k = c["unit"]["code"]
    p[k] = {"title": c["unit"]["title"], "types": [{**t, "n": n[f"{k}:{t['code']}"]} for t in c["types"] if n.get(f"{k}:{t['code']}")]}
(W / "patterns.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
print("單元", len(s["英語"]["英語"]), "題型", sum(len(v["types"]) for k, v in p.items() if k.startswith("EN-")))
