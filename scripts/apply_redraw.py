#!/usr/bin/env python3
"""重畫附圖上站：備份原圖 → 覆蓋 → 驗證；另可套用答案／題幹更正。

  python scripts/apply_redraw.py figures <模組名…>       # scripts/redraw/<模組>.py 的 DONE 清單
  python scripts/apply_redraw.py snapshot <更正.json…> [--senior]   # 同步 data/export 快照
  python scripts/apply_redraw.py text <更正.json> [--apply]   # [{id, answer?, stem?:[舊,新], option?:{標號:[舊,新]}, why}]
備份：assets bucket 的 backup/20261227/<原儲存鍵>（已有就不覆寫，保住最初的原圖）。
"""
import concurrent.futures as cf, hashlib, importlib, json, re, sys, time
from pathlib import Path
import requests
REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO), str(REPO / "scripts"), str(REPO / "scripts/redraw")]
from apps.api.storage import storage_key  # noqa: E402
from senior_upload import env  # noqa: E402
B, H = env(); BK = "backup/20261227/"; OBJ = f"{B}/storage/v1/object/"
LOG = REPO / "docs/agent/FIGURE_REDRAW.json"


def retry(fn):
    for i in range(5):
        try:
            r = fn()
            if r.status_code < 500 and r.status_code != 429: return r
        except requests.RequestException: pass
        time.sleep(2 ** i)
    raise RuntimeError("重試失敗")


def put(key, data, upsert): return retry(lambda: requests.post(f"{OBJ}assets/{key}", headers={**H, "Content-Type": "image/png", "x-upsert": str(upsert).lower()}, data=data, timeout=60))
def fetch(key): return retry(lambda: requests.get(f"{OBJ}authenticated/assets/{key}?v={time.time_ns()}", headers=H, timeout=60))


def one(f):
    k = storage_key(f); new = (REPO / "out/redraw/png" / f).read_bytes(); old = fetch(k)
    if old.status_code != 200: return f, f"原圖讀不到 {old.status_code}"
    if old.content == new: return f, "ok"
    r = put(BK + k, old.content, False)
    if r.status_code not in (200, 201) and "exist" not in r.text.lower() and "Duplicate" not in r.text: return f, "備份失敗 " + r.text[:80]
    if fetch(BK + k).status_code != 200: return f, "備份讀不到"
    r = put(k, new, True)
    if r.status_code not in (200, 201): return f, "上傳失敗 " + r.text[:80]
    return f, "ok" if hashlib.md5(fetch(k).content).digest() == hashlib.md5(new).digest() else "驗證不符"


def figures(mods):
    log = json.loads(LOG.read_text()) if LOG.exists() else {}
    for m in mods:
        mod = importlib.import_module(m); mod.render(mod.DONE)
        with cf.ThreadPoolExecutor(28) as ex: res = list(ex.map(one, mod.DONE))
        bad = [r for r in res if r[1] != "ok"]; log[m] = [f for f, s in res if s == "ok"]; print(m, "完成", len(log[m]), "失敗", bad)
    LOG.write_text(json.dumps(log, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")


def text(path, apply):
    from junior_review_tool import rows
    from junior_apply_review import req
    L = json.loads(Path(path).read_text()); db = {r["id"]: r for r in rows("question", "id,stem_md,group_stem,answer,answer_status,answer_source,review_note", {"id": f"in.({','.join(x['id'] for x in L)})"})}
    back = REPO / f"out/rollback_{Path(path).stem}.json"
    if apply and not back.exists(): back.write_text(json.dumps(db, ensure_ascii=False))
    for x in L:
        r = db[x["id"]]; p = {}
        if "answer" in x and r["answer"] != x["answer"]: p.update(answer=x["answer"], answer_status="ai_generated", answer_source="agent_fix", review_note=((r["review_note"] or "") + f"｜{x['why']}（原答案 {r['answer']}／{r['answer_source']}）").strip("｜"))
        if "stem" in x and x["stem"][0] in r["stem_md"]: p["stem_md"] = r["stem_md"].replace(*x["stem"]); p.setdefault("review_note", ((r["review_note"] or "") + "｜" + x["why"]).strip("｜"))
        if "group" in x and x["group"][0] in (r["group_stem"] or ""): p["group_stem"] = r["group_stem"].replace(*x["group"])
        print(x["id"], r["answer"], r["answer_status"], r["answer_source"], "→", {k: v for k, v in p.items() if k != "review_note"})
        if apply and p: req("PATCH", "/rest/v1/question", p, {"id": f"eq.{x['id']}"})
        for lab, (a, b) in x.get("option", {}).items():   # {"B": [舊, 新]}
            f = {"question_id": f"eq.{x['id']}", "label": f"eq.{lab}"}; o = retry(lambda: requests.get(f"{B}/rest/v1/option", headers=H, params={**f, "select": "content_md"}, timeout=60)).json()[0]; print("  選項", lab, o["content_md"], "→", b)
            if apply and a in o["content_md"]: req("PATCH", "/rest/v1/option", {"content_md": o["content_md"].replace(a, b)}, f)



EXP = 'export_senior' if '--senior' in sys.argv else 'export'


def snapshot(paths):
    """把更正檔套到 data/export/questions.jsonl.gz（逐行改，其餘位元不動）"""
    import gzip
    X = {x["id"]: x for p in paths for x in json.loads(Path(p).read_text())}; f = REPO / f"data/{EXP}/questions.jsonl.gz"; out = []; n = 0
    for l in gzip.open(f, "rt", encoding="utf-8"):
        q = re.search(r'"id": ?"([^"]+)"', l)[1]; dump = lambda d, s=(", ", ": ") if l.startswith('{"id": ') else (",", ":"): json.dumps(d, ensure_ascii=False, separators=s) + "\n"
        if q in X:
            d, x = json.loads(l), X[q]; assert dump(d) == l, "格式不符"; n += 1
            if "answer" in x: d.update(answer=x["answer"], answer_grade="C", answer_source="agent_fix")
            if "stem" in x: d["stem"] = d["stem"].replace(*x["stem"])
            if "group" in x: d["group_stem"] = (d["group_stem"] or "").replace(*x["group"])
            for o in d["options"]:
                if o["label"] in x.get("option", {}): o["text"] = o["text"].replace(*x["option"][o["label"]])
            l = dump(d)
        out.append(l)
    with open(f, "wb") as h, gzip.GzipFile(fileobj=h, mode="wb", mtime=0, filename="") as g: g.write("".join(out).encode())
    print("快照更新", n, "／", len(X), "總題數", len(out))


if __name__ == "__main__":
    if sys.argv[1] == "figures": figures(sys.argv[2:])
    elif sys.argv[1] == "snapshot": snapshot([a for a in sys.argv[2:] if a != "--senior"])
    else: text(sys.argv[2], "--apply" in sys.argv)
