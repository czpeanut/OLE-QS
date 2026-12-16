#!/usr/bin/env python3
"""階段 2 題型目錄／回標／難度 驗收後寫回。
  python scripts/apply_p2_labels.py plan|apply <P2_pilot 交回資料夾(含 units_index.jsonl 與 out/)> 
寫入：
  data/curriculum/junior_patterns/<科目>/<unit_id>.json   題型目錄（進 repo）
  question.difficulty            只補資料庫裡沒有難度的題
  tag pattern  value ＝ <單元鍵>:<題型代號>   單元鍵＝<子科目>_<出版社|共用>_<年級>-<學期>_<單元代號>
  tag dimension value ＝ <科目>:<向度代號>（國文、英語）
  tag flag 難度未校準
先存回復檔 out/p2_rollback_*.json。
"""
import collections, concurrent.futures as cf, json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from junior_apply_review import req  # noqa: E402
from junior_review_tool import rows  # noqa: E402

R = Path(__file__).resolve().parent.parent
mode, src = sys.argv[1], Path(sys.argv[2])
rd = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
idx = rd(src / "units_index.jsonl")
plan = {"pattern": {}, "dimension": {}, "difficulty": {}}
cats = {}
for u in idx:
    uid = u["unit_id"]
    if not (src / "out" / uid / "catalog.json").is_file():   # 尚未交回的單元（部分交件）略過
        continue
    pub = u["出版社"] or "共用"
    key = f'{u["子科目"]}_{pub}_{u["年級"]}-{u["學期"]}_{u["單元代號"]}'   # 子科目要放進鍵：各子科節次代號會重複
    cat = json.loads((src / "out" / uid / "catalog.json").read_text(encoding="utf-8"))
    if "types" not in cat and len(cat) == 1:  # 也接受 {單元鍵: {title, types}} 的數學目錄格式
        cat = next(iter(cat.values()))
    if isinstance(cat.get("dimensions"), dict):  # 也接受 {代號: 名稱}
        cat["dimensions"] = [{"code": k, "name": v} for k, v in cat["dimensions"].items()]
    cats[uid] = {"unit": {**{k: u[k] for k in ("科目", "子科目", "出版社", "年級", "學期", "單元代號", "單元名稱", "章")}, "key": key}, **cat}
    codes = {t["code"] for t in cat["types"]}
    for r in rd(src / "out" / uid / "labels.jsonl"):
        i = r["id"]
        if r.get("pattern") in codes:
            plan["pattern"][i] = f'{key}:{r["pattern"]}'
        if u["科目"] in ("國文", "英語") and r.get("dimension"):
            plan["dimension"][i] = f'{u["科目"]}:{r["dimension"]}'
        plan["difficulty"][i] = int(r["difficulty"])
ids = sorted(plan["difficulty"])
cur = {}
for k in range(0, len(ids), 200):
    for r in rows("question", "id,difficulty", {"id": "in.(" + ",".join(ids[k:k + 200]) + ")"}):
        cur[r["id"]] = r["difficulty"]
miss = [i for i in ids if i not in cur]
hasd = [i for i in ids if cur.get(i) is not None]
print(f"題 {len(ids)}；資料庫找不到 {len(miss)}；已有難度（不覆蓋）{len(hasd)}；題型 tag {len(plan['pattern'])}；向度 tag {len(plan['dimension'])}")
if mode == "plan":
    sys.exit()
for uid, c in cats.items():
    p = R / "data/curriculum/junior_patterns" / c["unit"]["科目"] / f"{uid}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")
(R / "out").mkdir(exist_ok=True)
(R / "out" / f"p2_rollback_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(json.dumps({"ids": ids, "difficulty_set_for": [i for i in ids if cur.get(i) is None and i in cur]}), encoding="utf-8")
ok = [i for i in ids if i in cur]
setd = [i for i in ok if cur[i] is None]
by = collections.defaultdict(list)
for i in setd:
    by[plan["difficulty"][i]].append(i)
jobs = [(d, l[k:k + 60]) for d, l in by.items() for k in range(0, len(l), 60)]
with cf.ThreadPoolExecutor(6) as ex:
    list(ex.map(lambda j: req("PATCH", "/rest/v1/question", {"difficulty": j[0]}, {"id": "in.(" + ",".join(j[1]) + ")"}), jobs))
print("難度已寫", len(setd))
def tags(axis, mp, extra=None):
    ii = sorted(i for i in mp if i in cur)
    for k in range(0, len(ii), 60):
        c = ii[k:k + 60]
        q = {"axis": f"eq.{axis}", "question_id": "in.(" + ",".join(c) + ")"}
        if axis == "flag":  # flag 軸還有其他旗標（待審題、附圖待重裁），只換自己這一種
            q["value"] = f"eq.{mp[c[0]]}"
        req("DELETE", "/rest/v1/tag", params=q)
        req("POST", "/rest/v1/tag", [{"question_id": i, "axis": axis, "value": mp[i], "is_primary": axis == "pattern", "labeled_by": "agent"} for i in c])
    print(axis, "tag", len(ii))
tags("pattern", plan["pattern"]); tags("dimension", plan["dimension"])
tags("flag", {i: "難度未校準" for i in setd})
