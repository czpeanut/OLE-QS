#!/usr/bin/env python3
"""國中非數學科題型目錄 → 網站 web/lib/data/patterns.json（鍵＝題目 tag 的單元鍵，例如 翰林_8-2_6-1、共用_7-1_B1-01）。
python scripts/build_web_junior_patterns.py [標註交回資料夾…]   # 資料夾內 out/<unit_id>/labels.jsonl 用來算各題型題數（沒有就記 0）
數學（7-1_1-1）與高中（單元代號）的鍵不動；可重跑。
"""
import collections, glob, json, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
f = R / "web/lib/data/patterns.json"
pats = json.loads(f.read_text(encoding="utf-8"))
n = collections.Counter()
for d in sys.argv[1:]:
    for lf in glob.glob(f"{d}/out/*/labels.jsonl"):
        uid = Path(lf).parent.name
        for l in open(lf, encoding="utf-8"):
            if l.strip():
                p = json.loads(l).get("pattern")
                if p:
                    n[(uid, p)] += 1
added = 0
for cf in sorted(glob.glob(str(R / "data/curriculum/junior_patterns/*/*.json"))):
    c = json.loads(open(cf, encoding="utf-8").read())
    uid = Path(cf).stem
    key = c["unit"]["key"]
    old = {t["code"]: t.get("n", 0) for t in pats.get(key, {}).get("types", [])}  # 沒傳該科交回資料夾時保留舊題數
    types = c.get("types") or next(iter(v for k, v in c.items() if isinstance(v, dict) and "types" in v), {}).get("types", [])
    pats[key] = {"title": c["unit"].get("單元名稱", ""), "types": [{"code": t["code"], "name": t["name"], "desc": t.get("desc", ""),
                                                              "n": n[(uid, t["code"])] or t.get("n") or old.get(t["code"], 0)} for t in types]}
    added += 1
f.write_text(json.dumps(pats, ensure_ascii=False), encoding="utf-8")
print(f"國中非數學科題型目錄 {added} 單元 → patterns.json（共 {len(pats)} 鍵）")
