#!/usr/bin/env python3
"""低質感圖清理成品上站：out/clean/png。雲端現圖與本機底圖不同者略過；原圖先備份（已有不覆寫）；上傳後回讀比對。可續跑。
  python scripts/apply_clean.py <分片> <總片數> [秒數]   → out/figure_quality/cleanup_<i>.jsonl"""
import concurrent.futures as cf, json, sys, time
from apply_redraw import REPO, BK, fetch, put, storage_key
i, n = int(sys.argv[1]), int(sys.argv[2]); T0, lim = time.time(), float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
def go(f):
    if time.time() - T0 > lim: return f, "未做"
    try:
        new = (REPO / "out/clean/png" / f).read_bytes(); k = storage_key(f); cur = fetch(k)
        if cur.status_code != 200: return f, "讀不到"
        if cur.content == new: return f, "ok"
        a, b = REPO / "out/redraw/png" / f, REPO / "out/figs" / f
        if cur.content != (a if a.is_file() else b).read_bytes(): return f, "雲端已改過"
        if not a.is_file():   # 裁過的那批先前已備份最初原圖
            r = put(BK + k, cur.content, False)
            if r.status_code not in (200, 201) and "exist" not in r.text.lower() and "Duplicate" not in r.text: return f, "備份失敗"
        r = put(k, new, True)
        if r.status_code not in (200, 201): return f, "上傳失敗"
        return f, "ok" if fetch(k).content == new else "驗證不符"
    except Exception as e: return f, repr(e)[:80]
if __name__ == "__main__":
    skip = set(json.loads((REPO / "docs/agent/FIGURE_CLEAN_SKIP.json").read_text())) if (REPO / "docs/agent/FIGURE_CLEAN_SKIP.json").is_file() else set()
    o = REPO / f"out/figure_quality/cleanup_{i}.jsonl"; done = {json.loads(l)[0] for l in open(o, encoding="utf-8") if json.loads(l)[1] == "ok"} if o.is_file() else set()
    root = REPO / "out/clean/png"; F = [f for f in sorted(str(p.relative_to(root)) for p in root.rglob("*.png"))[i::n] if f not in done and f not in skip]; C = {}
    with cf.ThreadPoolExecutor(20) as ex, open(o, "a", encoding="utf-8") as h:
        for f, s in ex.map(go, F): C[s] = C.get(s, 0) + 1; h.write(json.dumps([f, s], ensure_ascii=False) + "\n") if s != "未做" else None
    print(C)
