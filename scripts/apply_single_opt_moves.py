#!/usr/bin/env python3
"""「僅單一選項有圖、其實是題幹圖」→ 選項圖移回題幹（asset scope=question）。
來源 docs/agent/SINGLE_OPT_IMAGE_AUDIT.json（U）；M 逐張目視後決定的清單在 docs/agent/SINGLE_OPT_DECISIONS.json：
  move   → 移題幹；keep → 選項內嵌圖（化學式、商標、選項自帶的圖），不動；
  check  → 圖與題目對不上（疑似鄰題的圖），不動、留人工。
另外：題幹已有 Markdown 表格（| --- |）者不移（避免同一張表出現兩次），列入 skipped_table。
  python scripts/apply_single_opt_moves.py plan|apply
回復檔 out/single_opt_rollback_*.json。
"""
import json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from junior_apply_review import req  # noqa: E402
from junior_review_tool import rows  # noqa: E402

R = Path(__file__).resolve().parent.parent
aud = json.loads((R / "docs/agent/SINGLE_OPT_IMAGE_AUDIT.json").read_text(encoding="utf-8"))
dec = json.loads((R / "docs/agent/SINGLE_OPT_DECISIONS.json").read_text(encoding="utf-8"))
by_q = {i["q"]: i for i in aud["likely_stem_in_option"]}
todo = [by_q[q] for q in dec["move"]]
plan, skipped = [], {"gone": [], "table": [], "has_asset": []}
for i in todo:
    q, f = i["q"], i["img"]
    o = rows("option", "id,asset_file", {"question_id": f"eq.{q}", "asset_file": f"eq.{f}"})
    if not o:
        skipped["gone"].append(q)
        continue
    r = rows("question", "id,document_id,stem_md,number", {"id": f"eq.{q}"})[0]
    if "| ---" in (r["stem_md"] or "") or "|---" in (r["stem_md"] or ""):
        skipped["table"].append(q)
        continue
    if rows("asset", "id", {"question_id": f"eq.{q}", "file": f"eq.{f}"}):
        skipped["has_asset"].append(q)
    plan.append((q, r["document_id"], o[0]["id"], f))
print(f"決定移 {len(todo)}；可移 {len(plan)}；選項已無此圖 {len(skipped['gone'])}；題幹已有表格 {len(skipped['table'])}")
if sys.argv[1] != "apply":
    sys.exit()
rb = {"option": {}, "asset_added": []}
for q, doc, oid, f in plan:
    rb["option"][oid] = f
    req("PATCH", "/rest/v1/option", {"asset_file": None}, {"id": f"eq.{oid}"})
    if q not in skipped["has_asset"]:
        body = {"document_id": doc, "question_id": q, "key": f"{q.rsplit('_', 2)[-2]}_{q.rsplit('_', 1)[-1]}_f1",
                "kind": "figure", "scope": "question", "file": f, "pending": False}
        req("POST", "/rest/v1/asset", [body])
        rb["asset_added"].append(body)
(R / "out").mkdir(exist_ok=True)
(R / "out" / f"single_opt_rollback_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(json.dumps({**rb, "skipped": skipped}, ensure_ascii=False, indent=1), encoding="utf-8")
print("已移", len(plan))
