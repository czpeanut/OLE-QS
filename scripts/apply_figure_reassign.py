#!/usr/bin/env python3
"""附圖錯位修正（單一選項有圖／題幹掛到鄰題圖），逐張目視後的決定在 docs/agent/FIGURE_REASSIGN.json。
  python scripts/apply_figure_reassign.py plan|apply
每筆 {"q","op","file","to"?,"drop"?,"why"}：
  detach  選項上的 file 拿掉（圖屬鄰題、與題幹重複，或與題幹補造的表格矛盾）
  stem    選項上的 file 移到題幹；有 drop 時先移除題幹上掛錯的圖
  assign  選項上的 file 拿掉，掛到 to 題的題幹；有 drop 時先移除 to 題題幹上掛錯的圖
  drop    只移除題幹上掛錯的 drop
只動 option.asset_file 與 asset 列，圖檔不刪。可重跑。回復檔 out/figure_reassign_rollback_*.json。
"""
import concurrent.futures as cf, json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from junior_apply_review import req  # noqa: E402
from junior_review_tool import rows  # noqa: E402

R = Path(__file__).resolve().parent.parent
P = json.loads((R / "docs/agent/FIGURE_REASSIGN.json").read_text(encoding="utf-8"))["items"]


def look(x):
    t = x.get("to") or x["q"]
    o = rows("option", "id,asset_file", {"question_id": f"eq.{x['q']}", "asset_file": f"eq.{x['file']}"}) if x.get("file") else []
    a = rows("asset", "*", {"question_id": f"eq.{t}"})
    d = rows("question", "id,document_id", {"id": f"eq.{t}"})
    return x, t, o, a, d


with cf.ThreadPoolExecutor(8) as ex:
    L = list(ex.map(look, P))
rb, todo = {"option": {}, "asset_deleted": [], "asset_added": []}, []
for x, t, o, a, d in L:
    if not d:
        sys.exit(f"找不到題目 {t}")
    dl = [r for r in a if r["file"] in x.get("drop", [])]
    add = None
    if x["op"] in ("stem", "assign") and not any(r["file"] == x["file"] for r in a):
        sec, n = t.rsplit("_", 2)[-2:]
        used = {r["key"] for r in rows("asset", "id,key", {"document_id": f"eq.{d[0]['document_id']}", "key": f"like.{sec}_{n}_*"})}   # (document_id, key) 唯一
        k = next(f"{sec}_{n}_f{i}" for i in range(1, 9) if f"{sec}_{n}_f{i}" not in used)
        add = {"document_id": d[0]["document_id"], "question_id": t, "key": k, "kind": "figure", "scope": "question", "file": x["file"], "pending": False}
    todo.append((o, dl, add))
print(f"{len(P)} 筆：拿掉選項圖 {sum(len(o) for o, _, _ in todo)}、移除題幹錯圖 {sum(len(d) for _, d, _ in todo)}、題幹掛上 {sum(a is not None for _, _, a in todo)}")
if sys.argv[1] != "apply":
    sys.exit()
for o, dl, add in todo:
    rb["option"].update({r["id"]: r["asset_file"] for r in o}); rb["asset_deleted"] += dl
    if add:
        rb["asset_added"].append(add)
(R / "out").mkdir(exist_ok=True)
(R / "out" / f"figure_reassign_rollback_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(json.dumps(rb, ensure_ascii=False, indent=1), encoding="utf-8")


def run(j):
    o, dl, add = j
    if add:   # 先掛上再拿掉，中途斷了也不會缺圖
        req("POST", "/rest/v1/asset", [add])
    for r in dl:
        req("DELETE", "/rest/v1/asset", params={"id": f"eq.{r['id']}"})
    for r in o:
        req("PATCH", "/rest/v1/option", {"asset_file": None}, {"id": f"eq.{r['id']}"})


with cf.ThreadPoolExecutor(8) as ex:
    list(ex.map(run, todo))
print("已套用")
