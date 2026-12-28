#!/usr/bin/env python3
"""裁掉圖緣殘字並上站：docs/agent/FIGURE_EDGE_TRIM.json（{檔名:[上,右,下,左]}）。雲端現圖與本機快取不同者略過，不覆蓋別人改過的圖。
  python scripts/apply_edge_trim.py <分片 i> <總片數>"""
import concurrent.futures as cf, json, sys
from PIL import Image
from apply_redraw import REPO, one, fetch, storage_key
T = json.loads((REPO / "docs/agent/FIGURE_EDGE_TRIM.json").read_text()); i, n = map(int, sys.argv[1:3])
def go(f):
    try:
        src = REPO / "out/figs" / f; k = storage_key(f); cur = fetch(k)
        o = REPO / "out/redraw/png" / f
        if cur.status_code != 200: return f, "讀不到"
        if o.is_file() and cur.content == o.read_bytes(): return f, "ok"
        if cur.content != src.read_bytes(): return f, "雲端已改過"
        g = Image.open(src); g.load(); w, h = g.size; t, r, b, l = T[f]; g = g.crop((l, t, w - r, h - b))
        if g.width < w * .6 or g.height < h * .6: return f, "裁太多"
        o.parent.mkdir(parents=True, exist_ok=True); g.save(o, "PNG"); return one(f)
    except Exception as e: return f, repr(e)[:90]
F = sorted(T)[i::n]
with cf.ThreadPoolExecutor(24) as ex: R = list(ex.map(go, F))
C = {}
for f, s in R: C.setdefault(s, []).append(f)
print({k: len(v) for k, v in C.items()}); (REPO / f"out/figure_quality/trim_{i}.json").write_text(json.dumps(C, ensure_ascii=False))
