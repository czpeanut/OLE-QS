"""依 out/figure_audit/fix_plan.json 修正線上附圖：撤掉無內容的圖、選項誤掛改回題幹、
附圖壞掉的題目收回（status=rejected＋flag 附圖待重裁）。回滾檔寫在 out/figure_audit/fix_rollback_*.json。"""
import json, sys, time
from pathlib import Path
import requests
sys.path.insert(0, str(Path(__file__).parent))
from senior_upload import env

R = Path(__file__).resolve().parent.parent
url, H = env(); s = requests.Session()
def get(t, **p): r = s.get(f"{url}/rest/v1/{t}", params={"select": "*", **p}, headers=H, timeout=60); r.raise_for_status(); return r.json()
def call(m, t, params=None, body=None):
    r = s.request(m, f"{url}/rest/v1/{t}", params=params, json=body, headers={**H, "Prefer": "return=minimal"}, timeout=60)
    if r.status_code >= 300: raise RuntimeError(f"{m} {t} {r.status_code} {r.text[:200]}")

P = json.load(open(R / "out/figure_audit/fix_plan.json", encoding="utf-8"))
hide_q = sorted({q for x in P["hide"] for q in x["q"]} | set(P.get("hide_q_extra", [])))
rb = {"status": {}, "tags_added": [], "assets_deleted": [], "options": {}, "assets_added": []}
go = "--go" in sys.argv
print("hide", len(hide_q), "remove_ref", len(P["remove_ref"]), "move", len(P["move_to_stem"]))
if not go: sys.exit()
for q in hide_q:
    row = get("question", id=f"eq.{q}")
    if not row: continue
    rb["status"][q] = row[0]["status"]
    call("PATCH", "question", {"id": f"eq.{q}"}, {"status": "rejected"})
    if not get("tag", question_id=f"eq.{q}", axis="eq.flag", value="eq.附圖待重裁"):
        call("POST", "tag", body=[{"question_id": q, "axis": "flag", "value": "附圖待重裁", "is_primary": False, "labeled_by": "agent"}])
        rb["tags_added"].append(q)
for x in P["remove_ref"]:
    f = x["f"]
    for a in get("asset", file=f"eq.{f}"):
        rb["assets_deleted"].append(a); call("DELETE", "asset", {"id": f"eq.{a['id']}"})
    for o in get("option", asset_file=f"eq.{f}"):
        rb["options"][o["id"]] = f; call("PATCH", "option", {"id": f"eq.{o['id']}"}, {"asset_file": None})
for f in P["move_to_stem"]:
    for o in get("option", asset_file=f"eq.{f}"):
        q = o["question_id"]; qr = get("question", id=f"eq.{q}", select="document_id")[0]
        key = f.split("/")[-1].rsplit("_opt", 1)[0] + "_f1"
        rb["options"][o["id"]] = f
        call("PATCH", "option", {"id": f"eq.{o['id']}"}, {"asset_file": None})
        if not get("asset", question_id=f"eq.{q}", file=f"eq.{f}"):
            call("POST", "asset", body=[{"document_id": qr["document_id"], "question_id": q, "key": key, "kind": "figure", "scope": "question", "file": f, "pending": False}])
            rb["assets_added"].append({"question_id": q, "file": f})
out = R / f"out/figure_audit/fix_rollback_{time.strftime('%Y%m%d_%H%M%S')}.json"
out.write_text(json.dumps(rb, ensure_ascii=False, indent=1), encoding="utf-8")
print("done", {k: len(v) for k, v in rb.items()}, out)
